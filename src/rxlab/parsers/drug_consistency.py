"""ilaclardb ürünlerinde etken adı ile ATC kodunun WHO adını karşılaştırır (K60).

Karşılaştırma jeton kümesi üzerindedir: WHO adındaki her içerik jetonu, ürünün etken
adlarındaki bir jetonla (harf denklikleri uygulanmış biçimde) eşleşmelidir. Tek etkenli ve
kombinasyon ürünlerinde aynı kural işler; kombinasyonda eksik jeton `kismi_eslesme` (belirsiz) verir.
Kullanım: python -I -m rxlab.parsers.drug_consistency [drug_ilaclardb_raw.json] [atc_who.json] [titck liste.json] [cikti.json]
"""

import json
import re
import sys
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from typing import TYPE_CHECKING

from rxlab.contracts.drug_consistency import (
    Audit,
    DrugConsistencyTable,
    KubMismatchDecision,
    KubMismatchManualTable,
    KubResult,
    ProductAudit,
    ProductResult,
)
from rxlab.contracts.drug_correction import DrugCorrection, DrugCorrectionTable
from rxlab.contracts.table_meta import TableMeta
from rxlab.parsers.titck_match import titck_etken, titck_indeksi
from rxlab.text import normalize_ad

if TYPE_CHECKING:
    from rxlab.parsers.kub_evidence import KubKaynagi

# Türkçe-İngilizce yazım denklikleri; sırayla uygulanır. Her satır testle sabitlenir.
HARF_DENKLIKLERI = (
    (r"ph", "f"),
    (r"th", "t"),
    (r"ch", "k"),
    (r"c(?=[eiy])", "s"),  # asetat ↔ acetate
    (r"que", "ke"),  # ketiapin ↔ quetiapine
    (r"c", "k"),  # kandesartan ↔ candesartan
    (r"x", "ks"),  # deferasiroks ↔ deferasirox
    (r"q", "k"),
    (r"y", "i"),  # sodyum ↔ sodium
    (r"w", "v"),
    (r"j", "g"),  # rasajilin ↔ rasagiline
    (r"z", "s"),  # kortizon ↔ cortisone
    (r"(?<=or)ur$", "id"),  # klorür ↔ chloride
    (r"(?<=dron)(at|ik|ic)$", ""),  # alendronat ↔ alendronic acid
    (r"(?<=n)i(?=um$)", ""),  # lantanyum ↔ lanthanum, alüminyum ↔ aluminium
    (r"(.)\1", r"\1"),  # çift harf: amoksisilin ↔ amoxicillin
    (r"(?<=...)e$", ""),  # sonda -in ↔ -ine, -ol ↔ -ole, -id ↔ -ide
)

# Sistematik TR↔EN yazım farkları: her kural sözcük başına ya da sonuna bağlıdır, genel harf denkliği
# değil. Kaynak: tur 3 incelemesi (yakin_eslesme'nin typo olmayan kısmı); kural eklenince negatif küme
# (aynı 4. düzey farklı INN çiftleri) 0 "tutarli" ve WHO sözcük dağarcığında 0 yeni INN çakışması
# testle korunur.
SISTEMATIK_YAZIM = (
    (r"^ostr", "estr"),  # östradiol/östriol/östrojen ↔ estradiol (ö→o katlanır)
    (
        r"(faktor|virus|toksoid|fibrinogen|imunoglobulin|kompleks)[iu]$",
        r"\1",
    ),  # Türkçe iyelik, kapalı kök listesi
    # Why: genel [ie]d→t nitrit/nitrid, sülfit/sülfid, klorit/klorid, amid/amit'i birleştirir; yalnız
    # TR/EN çiftinin birlikte görüldüğü kökler (WHO + ilaclardb + TİTCK dağarcığı taraması, tur 5)
    (
        r"(oksi|sorbi|kosi|sakari|tiasi|asetoni|senosi|furosemi|apalutami|pemetrekse)d$",
        r"\1t",
    ),
    (r"(?<=in|al)s$", ""),  # immunoglobulins, minerals, multivitamins: çoğul -s
    (r"(?<=ks)es$", ""),  # complexes çoğulu
)

# Tuz/hidrat/yapı sözcükleri; iki dilde de atılır (kanonik biçimleriyle)
_TUZ_HAM = [
    "hidroklorur",
    "hydrochloride",
    "hcl",
    "klorur",
    "chloride",
    "sodyum",
    "sodium",
    "potasyum",
    "potassium",
    "kalsiyum",
    "calcium",
    "magnezyum",
    "magnesium",
    "asetat",
    "acetate",
    "fumarat",
    "fumarate",
    "tartarat",
    "tartrate",
    "sitrat",
    "citrate",
    "sulfat",
    "sulphate",
    "sulfate",
    "besilat",
    "besylate",
    "maleat",
    "maleate",
    "mesilat",
    "mesylate",
    "bromur",
    "bromide",
    "fosfat",
    "phosphate",
    "monohidrat",
    "monohydrate",
    "dihidrat",
    "dihydrate",
    "susuz",
    "anhydrous",
    "hidrobromur",
    "hydrobromide",
    "disodyum",
    "disodium",
    "propionat",
    "propionate",
    "valerat",
    "valerate",
    "sukkinat",
    "succinate",
    "nitrat",
    "nitrate",
    "ksinafoat",
    "xinafoate",
    "dipropionat",
    "dipropionate",
    "trihidrat",
    "heptahidrat",
    "hemihidrat",
    "anhidr",
    "anhidrus",
    "dihidroklorur",
    "furoat",
    "furoate",
    "aksetil",
    "axetil",
    "olamin",
    "olamine",
    "trometamol",
    "tromethamine",
    "sileksetil",
    "cilexetil",
    "malat",
    "malate",
    "undekanoat",
    "undecanoate",
    "proksetil",
    "proxetil",
    "tosilat",
    "tosylate",
    "etabonat",
    "etabonate",
    "hipurat",
    "hippurate",
    "asetonid",
    "acetonide",
    "hidrojen",
    "hydrogen",
    "dimaleat",
    "karbonat",
    "carbonate",
    "tuz",
    "salt",
    "acid",
    "asit",
    "medicinal",
]
# İngilizce bağlaç ve genel sözcükler (WHO kombinasyon adları)
_DURAK_HAM = [
    "and",
    "with",
    "in",
    "of",
    "for",
    "the",
    "other",
    "combinations",
    "combination",
    "preparations",
    "plain",
    "excl",
    "incl",
    "psycholeptics",
    # WHO tanımlayıcı sözcükleri
    "human",
    "normal",
    "coagulation",
    "intravascular",
    "extravascular",
    "adm",
    "herba",
    "vit",
    "solution",
    "solusyonu",
    "acids",
    "purified",
    "antigen",
    "inactivated",
    "whole",
    "live",
    "attenuated",
    "levorotatory",
]

# WHO adı etken değil ATC grubu adıysa karşılaştırma anlamsız (belirsiz, who_adi_grup)
GRUP_SOZCUKLERI = frozenset(
    [
        "various",
        "preparations",
        "salt",
        "salts",
        "laxatives",
        "silicones",
        "derivatives",
        "multienzymes",
        "emulsions",
        "inhibitors",
        "natural",
        "plastic",
        "ring",
    ]
)

# Aynı etkenin Türkçe/WHO adı farklıysa (yazım denkliğiyle kapanmayan); iki yanda uygulanır.
# Her giriş: WHO ATC/DDD adı (kod; atcddd.fhi.no) ↔ TİTCK/ilaclardb adı. Yorum satırı girişin kaynağıdır.
# fmt: off
SINONIMLER = (
    # WHO N03AG01 valproic acid ↔ "Sodyum Valproat" (tuz, aynı aktif kısım)
    (r"valproat", "valproic"),
    # WHO M04AC01 colchicine ↔ kolşisin (ş→s katlanır; ch→k ile birleşmez)
    (r"kolsisin", "colchicine"),
    # WHO M03BX05 thiocolchicoside ↔ tiyokolşikosid
    (r"tiyokolsikosid", "thiocolchicoside"),
    # WHO A03BB01 butylscopolamine ↔ hiyosin-N-butilbromür (INN hyoscine butylbromide)
    (r"hiyosin n butil\w*", "butylscopolamine"),
    # WHO B01AC06 acetylsalicylic acid ↔ asetil salisilik asit
    (r"asetil salisilik", "acetylsalicylic"),
    # WHO C01DA02 glyceryl trinitrate ↔ nitrogliserin (aynı bileşik)
    (r"nitrogliserin|glyceryl trinitrate", "nitroglycerin"),
    # WHO J01CE08 benzathine benzylpenicillin ↔ benzatin penisilin
    (r"benzatin penisilin( g)?", "benzathine benzylpenicillin"),
    # WHO J01CE01 benzylpenicillin ↔ penisilin G (INN benzylpenicillin)
    (r"penisilin g", "benzylpenicillin"),
    # WHO J01CE02 phenoxymethylpenicillin ↔ penisilin V
    (r"penisilin v", "phenoxymethylpenicillin"),
    # WHO B03XA01 erythropoietin ↔ epoetin (zeta, alfa...: INN ailesi)
    (r"epoetin", "erythropoietin"),
    # WHO A07BA01 medicinal charcoal ↔ aktif kömür
    (r"aktif komur", "charcoal"),
    # WHO V03AB17 methylthioninium chloride ↔ metilen mavisi
    (r"metilen mavisi", "methylthioninium"),
    # WHO L01XX05 hydroxycarbamide ↔ hidroksiüre (hydroxyurea)
    (r"hidroksiure", "hydroxycarbamide"),
    # WHO A06AG04 glycerol ↔ gliserin
    (r"gliserin", "glycerol"),
    # WHO D06AX01 fusidic acid ↔ sodyum fusidat (tuz)
    (r"fusidat", "fusidic"),
    # WHO G02AB01 methylergometrine ↔ metilergonovin (USAN adı)
    (r"metilergonovin", "methylergometrine"),
    # WHO H03AA02 liothyronine ↔ triiodotironin (T3)
    (r"triiodotironin", "liothyronine"),
    # WHO J06BB04 hepatitis B immunoglobulin ↔ Hbs antikoru
    (r"hbs antikoru", "hepatitis b immunoglobulin"),
    # WHO D02AE01 carbamide ↔ üre
    (r"\bure\b", "carbamide"),
    # WHO B02BD coagulation factor ... ↔ faktör
    (r"faktor", "factor"),
    # WHO G03CA01 ethinylestradiol ↔ etinil estradiol
    (r"etinil\s*estradiol", "ethinylestradiol"),
    # WHO A11HA03 tocopherol ↔ vitamin E / alfa tokoferol
    (r"tocopherol vit e|vitamin e|alfa tokoferol", "tocopherol"),
    # WHO B03AB05 ferric oxide polymaltose complexes ↔ demir (III) hidroksit polimaltoz
    (r"dem\w+ iii", "ferric oxide"),
    # WHO A12CB zinc ↔ çinko
    (r"cinko", "zinc"),
    # WHO H02AB04 methylprednisolone ↔ metil prednisolon
    (r"metil prednisolon", "methylprednisolone"),
    # WHO R01BA02 pseudoephedrine ↔ psödoefedrin
    (r"psodoefedrin", "pseudoephedrine"),
    # WHO D08AG02 povidone-iodine ↔ povidon iyot
    (r"povidon iyo\w*", "povidone iodine"),
    # WHO D06BA01 silver sulfadiazine ↔ gümüş sülfadiazin
    (r"gumus", "silver"),
    # WHO J07AM01 tetanus toxoid ↔ tetanos toksoidi
    (r"tetano[sz]", "tetanus"),
    # WHO J07BC01 hepatitis b, purified antigen ↔ hepatit B antijeni
    (r"hepatitis", "hepatit"),
    # WHO J07AM51 ... diphtheria toxoid ↔ difteri toksoidi
    (r"diphtheria", "difteri"),
    # WHO G03GA01 chorionic gonadotrophin ↔ koryonik gonadotropin
    (r"gonadotrophin", "gonadotropin"),
    # WHO B03AA07 ferrous sulfate ↔ fero sülfat
    (r"ferrous", "fero"),
    # WHO B05AA07 hydroxyethylstarch ↔ hidroksietil nişasta
    (r"hydroxyethylstarch", "hidroksietil nisasta"),
    # WHO J06BA02 immunoglobulins ↔ immünglobülin (yazım)
    (r"imm?unglobulin", "immunoglobulin"),
    # K68 INN ↔ USAN/BAN ad çiftleri (aynı bileşik). Kaynak notu: "WHO INN: x; USAN/BAN: y".
    # WHO INN: chlorphenamine (R06AB04); USAN/BAN: chlorpheniramine. TR klorfenamin kanonikte INN'e iner.
    (r"klorfeniramin|chlorpheniramine", "chlorphenamine"),
    # WHO INN: pramocaine (C05AD07); USAN: pramoxine. TR "pramoksin" USAN adından
    (r"pramoksin|pramoxine", "pramocaine"),
    # WHO INN: nitrofural (D08AF01); USAN: nitrofurazone
    (r"nitrofurazon(?:e)?", "nitrofural"),
    # WHO INN: tetryzoline (S01GA02); USAN: tetrahydrozoline
    (r"tetrahidrozolin|tetrahydrozoline", "tetryzoline"),
    # WHO INN: meclozine (R06AE05); USAN: meclizine
    (r"meklizin|meclizine", "meclozine"),
    # WHO INN: gadoxetic acid (V08CA10); USAN: gadoxetate disodium
    (r"gadoksetat|gadoxetate", "gadoxetic"),
    # TİTCK Omegaven etkin maddeleri EPA+DHA ↔ ilaclardb "Balık Yağı" (aynı ürün; TİTCK etkin madde listesi)
    (r"balik yagi", "eikozapentaenoik"),
    # WHO A06AD65 macrogol, combinations ↔ ilaclardb/KÜB "polietilen glikol 3350" (makrogol = polietilen glikol)
    (r"polietilen glikol 3350", "macrogol"),
    # K90 (K88 onayı; bağımsız doğrulama dogrulama-sinonim-106): TR yazım/ad farkı ↔ WHO adı, aynı bileşik
    # WHO A11CC05 colecalciferol ↔ vitamin D3
    (r"\bvitamin d ?3\b", "kolekalsiferol"),
    # WHO R05CA12 hederae helicis folium ↔ Hedera helix yaprak ekstresi
    (r"hedera helix", "hederae helicis folium"),
    # WHO D06BB10 imiquimod ↔ imikimod
    (r"imikimod", "imiquimod"),
    # WHO H03AA03 levothyroxine and liothyronine ↔ L-tiroksin; sınırsız "tiroksin" levotiroksin'i bozar
    (r"\btiroksin\b", "levothyroxine"),
    # WHO M03AX01 botulinum toxin ↔ Clostridium botulinum tip A toksin / botulinum toksini
    (r"clostridium botulinum tip a toksin\w*|botulinum toksini", "botulinum toxin"),
    # WHO B03BA01 cyanocobalamin ↔ "Siyanokobalamin (vit. B12)" / TİTCK "B12 vitamini"; dar: hidrokso/metil kobalamin (vitamin B12) eşitlenmez
    (r"(?<=siyanokobalamin )(?:vit|vitamin) b12|b12 vitamini", "siyanokobalamin"),
    # WHO L01FG02 ramucirumab ↔ ramisirumab (TİTCK yazımı)
    (r"ramisirumab", "ramucirumab"),
    # WHO L01DB02 daunorubicin ↔ daunorubusin (TİTCK yazımı)
    (r"daunorubusin", "daunorubicin"),
    # WHO N05CM18 dexmedetomidine ↔ deksmetomidin/deksmedetomidin
    (r"deksmetomidin|deksmedetomidin", "dexmedetomidine"),
    # WHO D07AB01 clobetasone ↔ klobetazon 17-bütirat; dar çift: butirat tuz listesine eklenmez (D07AB02 ayrımı)
    (r"klobetazon 17 butirat", "clobetasone"),
    # WHO B03AB09 ferric proteinsuccinylate ↔ demir proteinsüksinilat; "demir" genel ferric yapılmaz
    (r"demir proteinsuksinilat", "ferric proteinsuccinylate"),
    # WHO B03AB05/B03AD04 ferric oxide polymaltose complexes ↔ demir (III) hidroksit polimaltoz kompleksi
    (r"ferric oxide polymaltose complexes", "ferric oxide"),
    # WHO S01BA07 fluorometholone ↔ florometalon/florometolon
    (r"florometalon|florometolon", "fluorometholone"),
    # WHO M05BB03 alendronic acid and colecalciferol ↔ ilaclardb yazım hatası "Kalekalsiferol"
    (r"kalekalsiferol", "kolekalsiferol"),
    # WHO B03AE01 iron, vitamin b12 and folic acid ↔ demir; sınırlı: "dem\w+ iii" önce işler
    (r"\bdemir\b", "iron"),
    # WHO J06BB01 anti-D (rh) immunoglobulin ↔ anti-D immünoglobulini
    (r"anti d immunoglobulini", "anti d rh immunoglobulin"),
    # WHO C10AB11 choline fenofibrate ↔ fenofibrik asit (kolin tuzu, aynı aktif kısım)
    (r"kolin fenofibrat|choline fenofibrate", "fenofibrik asit"),
    # WHO V08AD01 ethyl esters of iodised fatty acids ↔ iyodize yağ asitleri etil esterleri
    (r"iyodize yag asitleri etil esterleri", "ethyl esters of iodised fatty acids"),
    # WHO J01AA02 doxycycline ↔ ilaclardb/TİTCK yazım hatası "Doksisilin"
    (r"doksisilin", "doxycycline"),
    # WHO D01AC11 oxiconazole ↔ oksinazol/oksikonazol
    (r"oksinazol|oksikonazol", "oxiconazole"),
    # WHO R05CB13 dornase alfa (desoxyribonuclease) ↔ dornaz alfa; parantez aynı enzimin adı
    (r"desoxyribonuclease", ""),
    # WHO N01BB03 mepivacaine ↔ mepivakin/mepivakain
    (r"mepivakin|mepivakain", "mepivacaine"),
    # WHO B02BA01 phytomenadione ↔ vitamin K1 / fitomenadion
    (r"vitamin k ?1|k1 vitamini|fitomenadion", "phytomenadione"),
    # WHO J07AM01 tetanus toxoid ↔ TİTCK adsorbe niteleyicisi; dar: antasit alüminyum hidroksitine dokunmaz
    (r"aluminyum hidroksite adsorbe", ""),
    # WHO A16AX01 thioctic acid ↔ alfa lipoik asit
    (r"tioktik|alfa lipoik", "thioctic"),
)
# fmt: on

# Yöntem kısayolu: WHO eşanlamı DEĞİL. Kullanıcı onayı bekler (kaldırılırsa etkisi taslakta sayılır).
YONTEM_KISAYOLLARI = (
    # K67 (2026-11-14, kullanıcı onayı): kolistimetat = kolistin. Colistimethate colistin'in prodrug/tuz
    # formu (ayrı INN, aynı ATC J01XB01); WHO sayfası colistimethate'i anmaz. Dayanan ürünler çıktıda
    # `kisayola_dayanan` ve `tutarli_kanit["kisayol:kolistimetat"]` ile görünür.
    (r"kolistimetat", "colistin"),
    # K74 (2026-11-14, kullanıcı onayı): ön-ilaçlar aktif forma iner (K67 emsali). Fosaprepitant
    # aprepitant'ın IV ön-ilacı (WHO A04AD12 aprepitant), mikofenolat mofetil mikofenolik asidin
    # (WHO L04AA06 mycophenolic acid). Dayanan ürünler `kisayola_dayanan` ve `tutarli_kanit`ta görünür.
    (r"fosaprepitant", "aprepitant"),
    (r"mikofenolat mofetil", "mikofenolik asit"),
)

# Çok sözcüklü sınıf ifadeleri tek jetona iner (WHO adı "X and beta-lactamase inhibitor")
_SINIF_IFADELERI = (
    (r"beta lactamase inhibitors?", "betalactamaseinhibitor"),
    (r"decarboxylase inhibitors?", "decarboxylaseinhibitor"),
    # D01AC20 adı; triazol üyesi eklenmedi, yalnız imidazol (K86)
    (r"imidazoles triazoles", "imidazoles"),
)

# WHO ATC sınıf sözcüğü ("losartan and diuretics") → o sınıfta kabul edilen tek maddeler.
# Kaynak: WHO ATC/DDD dizini (sources/who_atc/ altındaki sayfalar, 2026-11-14): C03AA, C03BA, C03BC,
# C03BD, C03BX, C03CA, C03CC, C03CD, C03CX, C03DA, C03DB, C03XA tek madde satırları; S01A, D08A, N02,
# G03C, J01CG ilgili grup sayfaları. Ortak etken bu kümede değilse WHO sınıfta doğrulayamaz: belirsiz.
# K68 (2026-11-14, kullanıcı onayı): klavulanik asit ve benserazid WHO'da tek başına kodsuzdur; üyelikleri
# WHO J01CR02 "amoxicillin and beta-lactamase inhibitor" ve N04BA02 "levodopa and decarboxylase
# inhibitor" adlarındaki sınıf sözcüğünden elle yazıldı (ürün KÜB'ü varsa "Etkin madde" satırı ayrıca kanıt).
# Sınıf adının Türkçesi (diuretikler, antinfektifler, ostrogen) ilaclardb'de etken yerine yazılmıştır.
_TIYAZITLER = [
    "bendroflumethiazide", "hydroflumethiazide", "hydrochlorothiazide", "hidroklortiyazid",
    "chlorothiazide", "polythiazide", "trichlormethiazide", "cyclopenthiazide",
    "methyclothiazide", "cyclothiazide", "mebutizide",
]  # fmt: skip
_TIYAZIT_DISI_DIURETIKLER = [
    "quinethazone", "clopamide", "chlortalidone", "mefruside", "clofenamide", "metolazone",
    "meticrane", "xipamide", "indapamide", "clorexolone", "fenquizone", "mersalyl", "theobromine",
    "cicletanine", "furosemide", "bumetanide", "piretanide", "torasemide", "etacrynic acid",
    "tienilic acid", "muzolimine", "etozolin", "spironolactone", "potassium canrenoate",
    "canrenone", "eplerenone", "finerenone", "amiloride", "triamterene", "tolvaptan", "conivaptan",
    # WHO adı değil, ilaclardb'deki Türkçe yazımlar (kanonikte eşleşmeyenler)
    "furosemid", "spironolakton", "torasemid", "eplerenon", "finerenon", "diuretikler",
]  # fmt: skip
_SINIF_UYELERI_HAM = {
    "diuretics": _TIYAZITLER + _TIYAZIT_DISI_DIURETIKLER,
    # C03A Thiazides; klortalidon C03BA (C03B: excl. thiazides)
    "thiazides": _TIYAZITLER,
    # D06AX01 / J01XC01 / S01AA13 fusidic acid; S01AA23 netilmicin
    "antibiotics": ["fusidic acid", "netilmicin"],
    # S01A Antiinfectives: S01AA23, S01AB04
    "antiinfectives": ["netilmicin", "sulfacetamide", "antinfektifler"],
    # D08A Antiseptics: D08AH02, D08AH30; "qu" harf denkliği yok, Türkçe yazımlar ayrıca
    "antiseptics": ["chlorquinaldol", "clioquinol", "klorkinaldol", "kliokinol"],
    # N02BE01 (N02 Analgesics)
    "analgesics": ["paracetamol"],
    # G03CA01, G03CA03 (G03C Estrogens)
    "estrogen": ["ethinylestradiol", "estradiol", "ostrogen"],
    # WHO J01CG: sulbactam, tazobactam; K68: klavulanik asit
    "betalactamaseinhibitor": [
        "sulbactam",
        "tazobactam",
        "clavulanic acid",
        "klavulanat",
    ],
    # K68: benserazid, K74 (kullanıcı onayı): karbidopa (WHO N04BA02 sınıf adı)
    "decarboxylaseinhibitor": ["benserazide", "carbidopa"],
    # K86 (kullanıcı onayı): D01AC20 "imidazoles/triazoles in combination with corticosteroids".
    # Kaynak (sources/who_atc/): G01AF04 miconazole, D01AC05 isoconazole, D01AC07 tioconazole (imidazol
    # türevleri); D07AB09 triamcinolone, D07AC06 diflucortolone, D07AA02 hydrocortisone (kortikosteroid).
    # Yalnız K82 ürünlerinin düzeltilmiş etkenleri; tam sınıf listesi değil.
    "imidazoles": [
        "miconazole",
        "isoconazole",
        "tioconazole",
        "mikonazol",
        "izokonazol",
        "tiokonazol",
    ],
    "corticosteroids": [
        "triamcinolone",
        "diflucortolone",
        "hydrocortisone",
        "triamsinolon",
        "diflukortolon",
        "hidrokortizon",
    ],
}

# Tuz değil etkenin biçimini değiştiren sözcükler: ürün adında olup WHO adında yoksa uyum olmaz
_NITELEYICI_HAM = ("benzathine", "procaine")

# Yakın eşleşme yalnız "belirsiz" sonucudur, hiçbir yerde kanıt sayılmaz (dapagliflozin/empagliflozin 0,85)
EN_YAKIN_ESIK = 0.8


def kanonik(sozcuk: str) -> str:
    for desen, yerine in HARF_DENKLIKLERI + SISTEMATIK_YAZIM:
        sozcuk = re.sub(desen, yerine, sozcuk)
    return sozcuk


NITELEYICILER = frozenset(kanonik(s) for s in _NITELEYICI_HAM)
_DURAK = frozenset(kanonik(s) for s in _DURAK_HAM)
_ATILAN = frozenset(kanonik(s) for s in _TUZ_HAM + _DURAK_HAM)


_KATLA = str.maketrans("ıçğöşü", "icgosu")


def _katla(metin: str) -> str:
    ad = re.sub(r"[\W_]+", " ", metin.replace("İ", "i").replace("I", "ı").lower())
    return ad.translate(_KATLA)


def kisayol_adi(etkenler: list[str]) -> str | None:
    """Etken adlarında geçen yöntem kısayolu (K67); yoksa None. Tutarlılığın ona dayandığını işaretler."""
    ad = _katla(" ".join(etkenler))
    return next(
        (desen for desen, _ in YONTEM_KISAYOLLARI if re.search(desen, ad)), None
    )


def jetonlar(metin: str) -> set[str]:
    # Why: sinonimler normalize_ad'dan ÖNCE işler; normalize_ad "g" gibi tek harf birimleri
    # atar ("Penisilin G" → "penisilin")
    ad = _katla(metin)
    for desen, yerine in SINONIMLER + YONTEM_KISAYOLLARI + _SINIF_IFADELERI:
        ad = re.sub(desen, yerine, ad)
    sozcukler = [kanonik(s) for s in normalize_ad(ad).split()]
    icerik = {k for k in sozcukler if k not in _ATILAN}
    # Why: ad tuz sözcüklerinden ibaretse ("sodyum klorür") sözcükler adın kendisidir
    return icerik or {k for k in sozcukler if k not in _DURAK}


SINIF_UYELERI = {
    kanonik(sinif): frozenset().union(*(jetonlar(ad) for ad in adlar))
    for sinif, adlar in _SINIF_UYELERI_HAM.items()
}
SINIF_ORTAGI = frozenset(SINIF_UYELERI)


def _tek_madde(who_adi: str) -> bool:
    return not re.search(r" and |,|combination|/|various|\bwith\b", who_adi)


# Madde adı olmayan tanımlayıcılar (vitamin D3, kompleksi...)
_TANIMLAYICI = frozenset(
    kanonik(s) for s in ["vitamin", "vitamini", "vit", "kompleks", "kompleksi", "tip"]
)


def madde_sozlugu(adlar: dict[str, str]) -> frozenset[str]:
    """Tek maddeli WHO adlarındaki içerik jetonları (ürün etkenindeki fazla madde adını tanımak için)."""
    sozluk = frozenset().union(
        *(jetonlar(ad) for ad in adlar.values() if _tek_madde(ad))
    )
    return sozluk - _TANIMLAYICI


def siniflandir(
    etkenler: list[str], who_adi: str, sozluk: frozenset[str] = frozenset()
) -> tuple[str, str]:
    """(sinif, neden). sinif: tutarli | tutarsiz | belirsiz.

    `sozluk` verilirse: tek maddeli WHO adına karşı üründe sözlükte geçen fazladan madde adı
    (insulin lispro ↔ "insulin") kısmi eşleşmedir.
    """
    if GRUP_SOZCUKLERI & set(normalize_ad(who_adi).split()):
        return "belirsiz", "who_adi_grup"
    who = jetonlar(who_adi)
    urun = set().union(*(jetonlar(e) for e in etkenler))
    if not who:
        return "belirsiz", "who_adi_grup"
    sinif = who & SINIF_ORTAGI
    who -= sinif
    uyeler = frozenset().union(*(SINIF_UYELERI[x] for x in sinif))
    if not who:
        # Ad yalnız sınıf sözcüklerinden oluşur: her sınıftan üye var, fazla madde yok
        if all(urun & SINIF_UYELERI[x] for x in sinif) and urun <= uyeler:
            return "tutarli", ""
        return "belirsiz", "who_adi_grup"
    tam = {w for w in who if w in urun}
    yakin = {
        w
        for w in who - tam
        if any(SequenceMatcher(None, w, u).ratio() >= EN_YAKIN_ESIK for u in urun)
    }
    if tam == who and sinif and not (urun - tam) & uyeler:
        # ortak WHO'da o sınıfta değil ya da yok: tek etken, kombinasyon ATC'si
        return "belirsiz", "kismi_eslesme"
    if tam == who and urun & NITELEYICILER - who:
        return "belirsiz", "kismi_eslesme"
    if tam == who and not sinif and _tek_madde(who_adi) and (urun - who) & sozluk:
        return "belirsiz", "kismi_eslesme"
    if tam == who:
        return "tutarli", ""
    if tam | yakin == who:
        return "belirsiz", "yakin_eslesme"
    if tam or yakin:
        return "belirsiz", "kismi_eslesme"
    return "tutarsiz", "hic_eslesme"


def atc_tek_bilesen_kombinasyonda(
    etkenler: list[str], who_adi: str, sozluk: frozenset[str]
) -> bool:
    """WHO adı tek bir maddedir; ürün onu ve en az bir başka bilinen maddeyi taşır (K90).

    Yalnız ATC kodu kombinasyonun bir bileşenini adlandırırsa doğru; KÜB eşitliği ayrıca aranır.
    """
    who = jetonlar(who_adi)
    urun = set().union(*(jetonlar(e) for e in etkenler))
    return bool(
        who
        and _tek_madde(who_adi)
        and not GRUP_SOZCUKLERI & set(normalize_ad(who_adi).split())
        and not who & SINIF_ORTAGI
        and who <= urun
        and not urun & NITELEYICILER - who
        and (urun - who) & sozluk
    )


def _uyumlu(sonuc: tuple[str, str]) -> bool:
    # Why: yakın yazım kanıt değildir; dapagliflozin/empagliflozin gibi farklı etkenler benzer
    return sonuc[0] == "tutarli"


def karar(
    etkenler: list[str],
    who_adi: str,
    titck: list[str] | None,
    adim: str | None = None,
    sozluk: frozenset[str] = frozenset(),
) -> tuple[str, str, str]:
    """(sinif, neden, kanit). sinif: tutarli | tutarsiz | belirsiz | denetim_disi.

    WHO adı birincil kanıt. TİTCK etkin maddesi (varsa) ikinci kanıttır: ilaclardb etkeniyle
    uyumluysa ürünün bilinen etkenleri iki kaynağın birleşimidir ve WHO adı onunla
    karşılaştırılır (eşanlamlı, sınıf sözcüğü farkları kapanır); çelişiyorsa etken yanlıştır.
    `adim` TİTCK eşlemesinin adımıdır; "marka" zayıf kanıttır, tek başına karar vermez.
    """
    sinif, neden = siniflandir(etkenler, who_adi, sozluk)
    if sinif == "tutarli":
        return sinif, "", "who"
    if not titck:
        if neden == "who_adi_grup":
            return "denetim_disi", neden, "yok"
        return sinif, neden, "who"
    if adim == "marka" and sinif == "tutarsiz":
        return sinif, neden, "who"
    sonuc = _titck_ile_karar(etkenler, who_adi, titck, sinif, neden, sozluk)
    if adim == "marka" and sonuc[0] in ("tutarli", "tutarsiz", "denetim_disi"):
        return "belirsiz", "titck_yalniz_marka_eslemesi", "titck"
    return sonuc


def _titck_ile_karar(
    etkenler: list[str],
    who_adi: str,
    titck: list[str],
    sinif: str,
    neden: str,
    sozluk: frozenset[str],
) -> tuple[str, str, str]:
    etken_titck = siniflandir(etkenler, ", ".join(titck))
    if etken_titck[0] == "tutarsiz":
        if sinif == "tutarsiz" or neden == "who_adi_grup":
            return "tutarsiz", "etken_titck_ile_celisiyor", "titck"
        return sinif, neden, "who"
    if neden == "who_adi_grup":
        # Why: grup adı ATC'yi doğrulamaz; yalnız ilaclardb ile TİTCK'in uyuştuğunu söyler
        if _uyumlu(etken_titck):
            return "denetim_disi", "who_adi_grup_titck_uyumlu", "titck"
        return "belirsiz", "titck_kismi_eslesme", "titck"
    birlesim = siniflandir(etkenler + titck, who_adi, sozluk)
    if _uyumlu(birlesim):
        return "tutarli", "", "titck"
    if birlesim[0] == "tutarsiz" and _uyumlu(etken_titck):
        return "tutarsiz", "atc_etken_titck_ile_celisiyor", "titck"
    return birlesim[0], birlesim[1], "titck"


def _titck_etkenler(ad: str, indeks: dict | None) -> tuple[list[str], str]:
    eslesme = titck_etken(ad, indeks) if indeks else None
    if not eslesme:
        return [], ""
    return re.split(r"\s*[+/;]\s*", eslesme[0]), eslesme[1]


# K79, K85: ilaç değil (tanı/yardımcı madde, V06 besin/mama/diyet ürünü); ATC'si 7 karakter olmasa da denetim dışı
ILAC_OLMAYAN_ATC_ONEKI = ("V07AY", "V04CL", "V06")

# KÜB eşitliği bu sınıflardaki ürünü "kub_etken" yapar (K64, K71: etken doğrulanır, ATC doğrulanmaz);
# tutarsız ürünlerde yalnız kanıt eklenir
_KUB_ILE_DOGRULANABILIR = ("belirsiz", "denetim_disi", "denetlenmedi")


def _duzeltilmis_denetim(
    d: DrugCorrection, adlar: dict, grup_adlari: dict, indeks, sozluk: frozenset[str]
) -> Audit:
    """Onaylı düzeltmenin etken + ATC çifti; ham denetimle aynı kurallar, KÜB adımı yok."""
    who_adi = adlar.get(d.atc, grup_adlari.get(d.atc, ""))
    if len(d.atc) != 7:
        ilac_degil = d.atc.startswith(ILAC_OLMAYAN_ATC_ONEKI)
        sinif, neden = (
            ("denetim_disi", "ilac_degil") if ilac_degil
            else ("denetlenmedi", "atc_7_karakter_degil")
        )  # fmt: skip
        return Audit(sinif=sinif, neden=neden, kanit="yok", who_adi=who_adi)
    if d.atc not in adlar:
        return Audit(
            sinif="denetlenmedi", neden="who_adi_yok", kanit="yok", who_adi=who_adi
        )
    titck, adim = _titck_etkenler(d.ad, indeks)
    sinif, neden, kanit = karar(d.etkenler, adlar[d.atc], titck, adim, sozluk)
    return Audit(
        sinif=sinif, neden=neden, kanit=kanit, who_adi=who_adi,
        titck_etken=titck, titck_adim=adim,
    )  # fmt: skip


def denetle(
    kimlik: dict,
    who: dict,
    titck_liste: list[dict],
    bugun: date | None = None,
    kub: "KubKaynagi | None" = None,
    kub_elle: dict[int, KubMismatchDecision] | None = None,
    duzeltme: dict[int, DrugCorrection] | None = None,
) -> DrugConsistencyTable:
    adlar = who["adlar"]
    indeks = titck_indeksi(titck_liste)
    sozluk = madde_sozlugu(adlar)
    grup_adlari = who.get("grup_adlari", {})
    sayim = dict.fromkeys(
        (
            "tutarli",
            "tutarsiz",
            "belirsiz",
            "denetim_disi",
            "denetlenmedi",
            "kub_etken",
        ),
        0,
    )
    nedenler: dict[str, int] = {}
    tutarli_kanit: dict[str, int] = {}
    kisayola_dayanan: dict[str, list[int]] = {}
    kub_sonuclari: list[KubResult] = []
    kub_olcum: dict[str, dict[str, int]] = {}
    urunler: list[ProductAudit] = []
    liste: dict[str, list[ProductResult]] = {
        "tutarsiz": [], "belirsiz": [], "denetim_disi": []
    }  # fmt: skip
    for u in kimlik["urunler"]:
        if not u["etkenler"]:
            red = "etken_yok"
        elif len(u["atc"]) != 7:
            red = "atc_7_karakter_degil"
        elif u["atc"] not in adlar:
            red = "who_adi_yok"
        else:
            red = None
        if red == "atc_7_karakter_degil" and u["atc"].startswith(
            ILAC_OLMAYAN_ATC_ONEKI
        ):
            sinif, neden, kanit, titck, adim = (
                "denetim_disi",
                "ilac_degil",
                "yok",
                [],
                "",
            )
        elif red:
            sinif, neden, kanit, titck, adim = "denetlenmedi", red, "yok", [], ""
        else:
            titck, adim = _titck_etkenler(u["ad"], indeks)
            sinif, neden, kanit = karar(
                u["etkenler"], adlar[u["atc"]], titck, adim, sozluk
            )
        kub_kanit = None
        if kub:
            onceki = sinif
            kub_kanit = kub.kanit(u["ad"], u["etkenler"], indeks)
            olcum = kub_olcum.setdefault(sinif, {})
            olcum[kub_kanit.durum] = olcum.get(kub_kanit.durum, 0) + 1
            if onceki == "tutarli":
                elle_karar = (kub_elle or {}).get(u["barkod"])
                kaydet = kub_kanit.durum == "farkli" or (
                    kub_kanit.durum == "esit" and kub_kanit.kardes
                )
                if kub_kanit.durum == "farkli" and elle_karar is None:
                    # K71: sınıflanıp onaylanana kadar tutarsız (onay bekliyor); sessizce tutarlı kalmaz
                    sinif, neden, kanit = "tutarsiz", "kub_farkli_siniflanmamis", "kub"
                elif (
                    kub_kanit.durum == "farkli"
                    and elle_karar.sinif == "gercek_etken_hatasi"
                ):
                    sinif, neden, kanit = "tutarsiz", "kub_etken_farkli", "kub"
            elif kub_kanit.durum == "esit" and onceki in _KUB_ILE_DOGRULANABILIR:
                kaydet = True
                if (
                    onceki == "belirsiz"
                    and neden == "kismi_eslesme"
                    and not kub_kanit.kardes
                    and atc_tek_bilesen_kombinasyonda(
                        u["etkenler"], adlar[u["atc"]], sozluk
                    )
                ):
                    # K90: ATC kombinasyonun bir bileşenini adlandırır, KÜB kümesi ilaclardb'ye eşit
                    sinif, neden, kanit = "tutarli", "", "kub"
                else:
                    sinif, neden, kanit = "kub_etken", "", "kub"
            elif (
                red == "atc_7_karakter_degil"
                and onceki == "denetlenmedi"
                and kub_kanit.durum == "kanit_disi"
            ):
                # K79: KÜB etkeni karşılaştırılamaz (bitkisel, biyolojik, aşı)
                kaydet = True
                sinif, neden, kanit = "denetim_disi", "kub_kanit_disi", "kub"
            else:
                kaydet = onceki == "denetlenmedi" and kub_kanit.durum != "ulasilamadi"
            if kaydet:
                kub_sonuclari.append(
                    KubResult(
                        barkod=u["barkod"],
                        ad=u["ad"],
                        onceki_sinif=onceki,
                        kub=kub_kanit,
                    )
                )
        sayim[sinif] += 1
        d = (duzeltme or {}).get(u["barkod"])
        urunler.append(
            ProductAudit(
                barkod=u["barkod"],
                ham=Audit(
                    sinif=sinif, neden=neden, kanit=kanit,
                    who_adi=adlar.get(u["atc"], grup_adlari.get(u["atc"], "")),
                    titck_etken=titck, titck_adim=adim,
                ),
                duzeltilmis=d and _duzeltilmis_denetim(d, adlar, grup_adlari, indeks, sozluk),
            )
        )  # fmt: skip
        if sinif == "denetlenmedi":
            nedenler[neden] = nedenler.get(neden, 0) + 1
            continue
        if sinif == "tutarli":
            kisayol = kisayol_adi(u["etkenler"] + titck)
            anahtar = (
                f"kisayol:{kisayol}" if kisayol
                else kanit if kanit in ("who", "kub") else f"titck:{adim}"
            )  # fmt: skip
            if kisayol:
                kisayola_dayanan.setdefault(kisayol, []).append(u["barkod"])
            tutarli_kanit[anahtar] = tutarli_kanit.get(anahtar, 0) + 1
        if sinif in liste:
            liste[sinif].append(
                ProductResult(
                    barkod=u["barkod"], ad=u["ad"], atc=u["atc"], etkenler=u["etkenler"],
                    who_adi=adlar.get(u["atc"], grup_adlari.get(u["atc"], "")), neden=neden, kanit=kanit, titck_etken=titck, titck_adim=adim,
                    kub=kub_kanit,
                )
            )  # fmt: skip
    ust = TableMeta(
        tablo="ilac_tutarlilik",
        kaynak="drug_ilaclardb_raw.json ↔ atc_who.json (WHO ATC/DDD Index) ↔ TİTCK KÜB listesi",
        kural_surum_tarihi=bugun or date.today(),
        gecerlilik_son=None,
    )
    # Why: atc_tamamla siniflandir'ı kullanır; modül düzeyinde içe aktarma döngü yaratır
    from rxlab.parsers.atc_complete import atc_tamamla

    return DrugConsistencyTable(
        ust=ust,
        atc_onerileri=atc_tamamla(kimlik, adlar, grup_adlari),
        sayim=sayim,
        denetlenmedi_nedenleri=nedenler,
        tutarli_kanit=tutarli_kanit,
        kisayola_dayanan=kisayola_dayanan,
        kub_kaniti="var" if kub else "yok",
        kub_sonuclari=kub_sonuclari,
        kub_olcum=kub_olcum,
        urunler=urunler,
        **liste,
    )


if __name__ == "__main__":
    k, w, t, c = (sys.argv[1:] + [None] * 4)[:4]
    k, w, t, c = (
        k or "rules/archive/drug_ilaclardb_raw.json",
        w or "rules/atc_who.json",
        t or "sources/kub/titck_liste/liste.json",
        c or "rules/archive/drug_consistency_audit.json",
    )
    kub_dizini = Path("sources/kub")
    kub = None
    if (kub_dizini / "txt").is_dir():
        from rxlab.parsers.kub_evidence import KubKaynagi

        # manifest_dry.json yalnız deneme koşusudur; indirilen belge değil
        manifestler = [
            kub_dizini / f"{ad}.json"
            for ad in (
                "manifest",
                "manifest_guncel",
                "manifest_elle",
                "manifest_birlesik",
            )
        ]
        kub = KubKaynagi(manifestler, kub_dizini / "txt")
    elle_yolu = Path("rules/archive/drug_kub_mismatch_approved.json")
    kub_elle = (
        {
            x.barkod: x
            for x in KubMismatchManualTable.model_validate_json(
                elle_yolu.read_text(encoding="utf-8")
            ).kararlar
        }
        if elle_yolu.is_file()
        else None
    )
    duzeltme_yolu = Path("rules/archive/drug_ingredient_correction_approved.json")
    duzeltme = {
        x.barkod: x
        for x in DrugCorrectionTable.model_validate_json(
            duzeltme_yolu.read_text(encoding="utf-8")
        ).duzeltmeler
    }
    tablo = denetle(
        json.loads(Path(k).read_text(encoding="utf-8")),
        json.loads(Path(w).read_text(encoding="utf-8")),
        json.loads(Path(t).read_text(encoding="utf-8"))["data"],
        kub=kub,
        kub_elle=kub_elle,
        duzeltme=duzeltme,
    )
    Path(c).write_text(
        json.dumps(tablo.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    bekleyen = sum(u.neden == "kub_farkli_siniflanmamis" for u in tablo.tutarsiz)
    print(tablo.sayim, tablo.denetlenmedi_nedenleri, f"kub_kaniti: {tablo.kub_kaniti}")
    print(f"KÜB farklı, elle tabloda yok (onay bekliyor): {bekleyen}")
