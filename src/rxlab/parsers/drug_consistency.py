"""ilaclardb ürünlerinde etken adı ile ATC kodunun WHO adını karşılaştırır (K60).

Karşılaştırma jeton kümesi üzerindedir: WHO adındaki her içerik jetonu, ürünün etken
adlarındaki bir jetonla (harf denklikleri uygulanmış biçimde) eşleşmelidir. Tek etkenli ve
kombinasyon ürünlerinde aynı kural işler; kombinasyonda eksik jeton `partial_match` (uncertain) verir.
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
from rxlab.contracts.drug_unsourced import DrugUnsourcedTable, UnsourcedProduct
from rxlab.contracts.table_meta import TableMeta
from rxlab.parsers.titck_match import titck_index, titck_ingredient
from rxlab.text import normalize_name

if TYPE_CHECKING:
    from rxlab.parsers.kub_evidence import KubSource

# Türkçe-İngilizce yazım denklikleri; sırayla uygulanır. Her satır testle sabitlenir.
LETTER_EQUIVALENTS = (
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
# değil. Kaynak: tur 3 incelemesi (near_match'nin typo olmayan kısmı); kural eklenince negatif küme
# (aynı 4. düzey farklı INN çiftleri) 0 "consistent" ve WHO sözcük dağarcığında 0 yeni INN çakışması
# testle korunur.
SYSTEMATIC_SPELLING = (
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
_SALT_RAW = [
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
_STOP_RAW = [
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

# WHO adı etken değil ATC grubu adıysa karşılaştırma anlamsız (uncertain, who_name_is_group)
GROUP_WORDS = frozenset(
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
SYNONYMS = (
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
METHOD_SHORTCUTS = (
    # K67 (2026-11-14, kullanıcı onayı): kolistimetat = kolistin. Colistimethate colistin'in prodrug/tuz
    # formu (ayrı INN, aynı ATC J01XB01); WHO sayfası colistimethate'i anmaz. Dayanan ürünler çıktıda
    # `relies_on_shortcut` ve `consistent_evidence["shortcut:kolistimetat"]` ile görünür.
    (r"kolistimetat", "colistin"),
    # K74 (2026-11-14, kullanıcı onayı): ön-ilaçlar aktif forma iner (K67 emsali). Fosaprepitant
    # aprepitant'ın IV ön-ilacı (WHO A04AD12 aprepitant), mikofenolat mofetil mikofenolik asidin
    # (WHO L04AA06 mycophenolic acid). Dayanan ürünler `relies_on_shortcut` ve `consistent_evidence`ta görünür.
    (r"fosaprepitant", "aprepitant"),
    (r"mikofenolat mofetil", "mikofenolik asit"),
)

# Çok sözcüklü sınıf ifadeleri tek jetona iner (WHO adı "X and beta-lactamase inhibitor")
_CLASS_EXPRESSIONS = (
    (r"beta lactamase inhibitors?", "betalactamaseinhibitor"),
    (r"decarboxylase inhibitors?", "decarboxylaseinhibitor"),
    # D01AC20 adı; triazol üyesi eklenmedi, yalnız imidazol (K86)
    (r"imidazoles triazoles", "imidazoles"),
)

# WHO ATC sınıf sözcüğü ("losartan and diuretics") → o sınıfta kabul edilen tek maddeler.
# Kaynak: WHO ATC/DDD dizini (sources/who_atc/ altındaki sayfalar, 2026-11-14): C03AA, C03BA, C03BC,
# C03BD, C03BX, C03CA, C03CC, C03CD, C03CX, C03DA, C03DB, C03XA tek madde satırları; S01A, D08A, N02,
# G03C, J01CG ilgili grup sayfaları. Ortak etken bu kümede değilse WHO sınıfta doğrulayamaz: uncertain.
# K68 (2026-11-14, kullanıcı onayı): klavulanik asit ve benserazid WHO'da tek başına kodsuzdur; üyelikleri
# WHO J01CR02 "amoxicillin and beta-lactamase inhibitor" ve N04BA02 "levodopa and decarboxylase
# inhibitor" adlarındaki sınıf sözcüğünden elle yazıldı (ürün KÜB'ü varsa "Etkin madde" satırı ayrıca kanıt).
# Sınıf adının Türkçesi (diuretikler, antinfektifler, ostrogen) ilaclardb'de etken yerine yazılmıştır.
_THIAZIDES = [
    "bendroflumethiazide", "hydroflumethiazide", "hydrochlorothiazide", "hidroklortiyazid",
    "chlorothiazide", "polythiazide", "trichlormethiazide", "cyclopenthiazide",
    "methyclothiazide", "cyclothiazide", "mebutizide",
]  # fmt: skip
_NON_THIAZIDE_DIURETICS = [
    "quinethazone", "clopamide", "chlortalidone", "mefruside", "clofenamide", "metolazone",
    "meticrane", "xipamide", "indapamide", "clorexolone", "fenquizone", "mersalyl", "theobromine",
    "cicletanine", "furosemide", "bumetanide", "piretanide", "torasemide", "etacrynic acid",
    "tienilic acid", "muzolimine", "etozolin", "spironolactone", "potassium canrenoate",
    "canrenone", "eplerenone", "finerenone", "amiloride", "triamterene", "tolvaptan", "conivaptan",
    # WHO adı değil, ilaclardb'deki Türkçe yazımlar (kanonikte eşleşmeyenler)
    "furosemid", "spironolakton", "torasemid", "eplerenon", "finerenon", "diuretikler",
]  # fmt: skip
_CLASS_MEMBERS_RAW = {
    "diuretics": _THIAZIDES + _NON_THIAZIDE_DIURETICS,
    # C03A Thiazides; klortalidon C03BA (C03B: excl. thiazides)
    "thiazides": _THIAZIDES,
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
_QUALIFIER_RAW = ("benzathine", "procaine")

# Yakın eşleşme yalnız "uncertain" sonucudur, hiçbir yerde kanıt sayılmaz (dapagliflozin/empagliflozin 0,85)
NEAREST_THRESHOLD = 0.8


def canonical(word: str) -> str:
    for pattern, instead in LETTER_EQUIVALENTS + SYSTEMATIC_SPELLING:
        word = re.sub(pattern, instead, word)
    return word


QUALIFIERS = frozenset(canonical(s) for s in _QUALIFIER_RAW)
_STOP = frozenset(canonical(s) for s in _STOP_RAW)
_DROPPED = frozenset(canonical(s) for s in _SALT_RAW + _STOP_RAW)


_FOLD = str.maketrans("ıçğöşü", "icgosu")


def _fold(text: str) -> str:
    name = re.sub(r"[\W_]+", " ", text.replace("İ", "i").replace("I", "ı").lower())
    return name.translate(_FOLD)


def shortcut_name(ingredients: list[str]) -> str | None:
    """Etken adlarında geçen yöntem kısayolu (K67); yoksa None. Tutarlılığın ona dayandığını işaretler."""
    name = _fold(" ".join(ingredients))
    return next(
        (pattern for pattern, _ in METHOD_SHORTCUTS if re.search(pattern, name)), None
    )


def tokens(text: str) -> set[str]:
    # Why: sinonimler normalize_name'dan ÖNCE işler; normalize_name "g" gibi tek harf birimleri
    # atar ("Penisilin G" → "penisilin")
    name = _fold(text)
    for pattern, instead in SYNONYMS + METHOD_SHORTCUTS + _CLASS_EXPRESSIONS:
        name = re.sub(pattern, instead, name)
    words = [canonical(s) for s in normalize_name(name).split()]
    content = {k for k in words if k not in _DROPPED}
    # Why: ad tuz sözcüklerinden ibaretse ("sodyum klorür") sözcükler adın kendisidir
    return content or {k for k in words if k not in _STOP}


CLASS_MEMBERS = {
    canonical(drug_class): frozenset().union(*(tokens(name) for name in names))
    for drug_class, names in _CLASS_MEMBERS_RAW.items()
}
CLASS_MAJORITY = frozenset(CLASS_MEMBERS)


def _single_ingredient(who_name: str) -> bool:
    return not re.search(r" and |,|combination|/|various|\bwith\b", who_name)


# Madde adı olmayan tanımlayıcılar (vitamin D3, kompleksi...)
_IDENTIFIER = frozenset(
    canonical(s) for s in ["vitamin", "vitamini", "vit", "kompleks", "kompleksi", "tip"]
)


def ingredient_dictionary(names: dict[str, str]) -> frozenset[str]:
    """Tek maddeli WHO adlarındaki içerik jetonları (ürün etkenindeki fazla madde adını tanımak için)."""
    dictionary = frozenset().union(
        *(tokens(name) for name in names.values() if _single_ingredient(name))
    )
    return dictionary - _IDENTIFIER


def classify(
    ingredients: list[str], who_name: str, dictionary: frozenset[str] = frozenset()
) -> tuple[str, str]:
    """(class, reason). class: consistent | inconsistent | uncertain.

    `sozluk` verilirse: tek maddeli WHO adına karşı üründe sözlükte geçen fazladan madde adı
    (insulin lispro ↔ "insulin") kısmi eşleşmedir.
    """
    if GROUP_WORDS & set(normalize_name(who_name).split()):
        return "uncertain", "who_name_is_group"
    who = tokens(who_name)
    product = set().union(*(tokens(e) for e in ingredients))
    if not who:
        return "uncertain", "who_name_is_group"
    drug_class = who & CLASS_MAJORITY
    who -= drug_class
    members = frozenset().union(*(CLASS_MEMBERS[x] for x in drug_class))
    if not who:
        # Ad yalnız sınıf sözcüklerinden oluşur: her sınıftan üye var, fazla madde yok
        if all(product & CLASS_MEMBERS[x] for x in drug_class) and product <= members:
            return "consistent", ""
        return "uncertain", "who_name_is_group"
    full_match = {w for w in who if w in product}
    near = {
        w
        for w in who - full_match
        if any(
            SequenceMatcher(None, w, u).ratio() >= NEAREST_THRESHOLD for u in product
        )
    }
    if full_match == who and drug_class and not (product - full_match) & members:
        # ortak WHO'da o sınıfta değil ya da yok: tek etken, kombinasyon ATC'si
        return "uncertain", "partial_match"
    if full_match == who and product & QUALIFIERS - who:
        return "uncertain", "partial_match"
    if (
        full_match == who
        and not drug_class
        and _single_ingredient(who_name)
        and (product - who) & dictionary
    ):
        return "uncertain", "partial_match"
    if full_match == who:
        return "consistent", ""
    if full_match | near == who:
        return "uncertain", "near_match"
    if full_match or near:
        return "uncertain", "partial_match"
    return "inconsistent", "no_match"


def atc_single_component_in_combination(
    ingredients: list[str], who_name: str, dictionary: frozenset[str]
) -> bool:
    """WHO adı tek bir maddedir; ürün onu ve en az bir başka bilinen maddeyi taşır (K90).

    Yalnız ATC kodu kombinasyonun bir bileşenini adlandırırsa doğru; KÜB eşitliği ayrıca aranır.
    """
    who = tokens(who_name)
    product = set().union(*(tokens(e) for e in ingredients))
    return bool(
        who
        and _single_ingredient(who_name)
        and not GROUP_WORDS & set(normalize_name(who_name).split())
        and not who & CLASS_MAJORITY
        and who <= product
        and not product & QUALIFIERS - who
        and (product - who) & dictionary
    )


def _compatible(result: tuple[str, str]) -> bool:
    # Why: yakın yazım kanıt değildir; dapagliflozin/empagliflozin gibi farklı etkenler benzer
    return result[0] == "consistent"


def verdict(
    ingredients: list[str],
    who_name: str,
    titck: list[str] | None,
    step: str | None = None,
    dictionary: frozenset[str] = frozenset(),
) -> tuple[str, str, str]:
    """(class, reason, evidence). class: consistent | inconsistent | uncertain | out_of_audit.

    WHO adı birincil kanıt. TİTCK etkin maddesi (varsa) ikinci kanıttır: ilaclardb etkeniyle
    uyumluysa ürünün bilinen etkenleri iki kaynağın birleşimidir ve WHO adı onunla
    karşılaştırılır (eşanlamlı, sınıf sözcüğü farkları kapanır); çelişiyorsa etken yanlıştır.
    `adim` TİTCK eşlemesinin adımıdır; "brand" zayıf kanıttır, tek başına karar vermez.
    """
    drug_class, reason = classify(ingredients, who_name, dictionary)
    if drug_class == "consistent":
        return drug_class, "", "who"
    if not titck:
        if reason == "who_name_is_group":
            return "out_of_audit", reason, "none"
        return drug_class, reason, "who"
    if step == "brand" and drug_class == "inconsistent":
        return drug_class, reason, "who"
    result = _decide_with_titck(
        ingredients, who_name, titck, drug_class, reason, dictionary
    )
    if step == "brand" and result[0] in ("consistent", "inconsistent", "out_of_audit"):
        return "uncertain", "titck_brand_only_match", "titck"
    return result


def _decide_with_titck(
    ingredients: list[str],
    who_name: str,
    titck: list[str],
    drug_class: str,
    reason: str,
    dictionary: frozenset[str],
) -> tuple[str, str, str]:
    ingredient_titck = classify(ingredients, ", ".join(titck))
    if ingredient_titck[0] == "inconsistent":
        if drug_class == "inconsistent" or reason == "who_name_is_group":
            return "inconsistent", "ingredient_conflicts_with_titck", "titck"
        return drug_class, reason, "who"
    if reason == "who_name_is_group":
        # Why: grup adı ATC'yi doğrulamaz; yalnız ilaclardb ile TİTCK'in uyuştuğunu söyler
        if _compatible(ingredient_titck):
            return "out_of_audit", "who_name_group_titck_consistent", "titck"
        return "uncertain", "titck_partial_match", "titck"
    union = classify(ingredients + titck, who_name, dictionary)
    if _compatible(union):
        return "consistent", "", "titck"
    if union[0] == "inconsistent" and _compatible(ingredient_titck):
        return "inconsistent", "atc_ingredient_conflicts_with_titck", "titck"
    return union[0], union[1], "titck"


def _titck_ingredients(name: str, index: dict | None) -> tuple[list[str], str]:
    matched = titck_ingredient(name, index) if index else None
    if not matched:
        return [], ""
    return re.split(r"\s*[+/;]\s*", matched[0]), matched[1]


# K79, K85: ilaç değil (tanı/yardımcı madde, V06 besin/mama/diyet ürünü); ATC'si 7 karakter olmasa da denetim dışı
NON_DRUG_ATC_PREFIX = ("V07AY", "V04CL", "V06")

# KÜB eşitliği bu sınıflardaki ürünü "kub_ingredient" yapar (K64, K71: etken doğrulanır, ATC doğrulanmaz);
# tutarsız ürünlerde yalnız kanıt eklenir
_KUB_VERIFIABLE = ("uncertain", "out_of_audit", "not_audited")


def _corrected_audit(
    d: DrugCorrection, names: dict, group_names: dict, index, dictionary: frozenset[str]
) -> Audit:
    """Onaylı düzeltmenin etken + ATC çifti; ham denetimle aynı kurallar, KÜB adımı yok."""
    who_name = names.get(d.atc, group_names.get(d.atc, ""))
    if len(d.atc) != 7:
        drug_not = d.atc.startswith(NON_DRUG_ATC_PREFIX)
        drug_class, reason = (
            ("out_of_audit", "not_a_drug") if drug_not
            else ("not_audited", "atc_not_7_chars")
        )  # fmt: skip
        return Audit(
            consistency_class=drug_class,
            reason=reason,
            evidence="none",
            who_name=who_name,
        )
    if d.atc not in names:
        return Audit(
            consistency_class="not_audited",
            reason="who_name_missing",
            evidence="none",
            who_name=who_name,
        )
    titck, step = _titck_ingredients(d.name, index)
    drug_class, reason, evidence = verdict(
        d.ingredients, names[d.atc], titck, step, dictionary
    )
    return Audit(
        consistency_class=drug_class, reason=reason, evidence=evidence, who_name=who_name,
        titck_ingredient=titck, titck_step=step,
    )  # fmt: skip


def audit(
    identity: dict,
    who: dict,
    titck_list: list[dict],
    today: date | None = None,
    kub: "KubSource | None" = None,
    kub_manual: dict[int, KubMismatchDecision] | None = None,
    correction: dict[int, DrugCorrection] | None = None,
    marked: dict[int, UnsourcedProduct] | None = None,
) -> DrugConsistencyTable:
    names = who["names"]
    index = titck_index(titck_list)
    dictionary = ingredient_dictionary(names)
    group_names = who.get("group_names", {})
    count = dict.fromkeys(
        (
            "consistent",
            "inconsistent",
            "uncertain",
            "out_of_audit",
            "not_audited",
            "kub_ingredient",
        ),
        0,
    )
    reasons: dict[str, int] = {}
    consistent_evidence: dict[str, int] = {}
    shortcut_based: dict[str, list[int]] = {}
    kub_results: list[KubResult] = []
    kub_measurement: dict[str, dict[str, int]] = {}
    products: list[ProductAudit] = []
    items: dict[str, list[ProductResult]] = {
        "inconsistent": [], "uncertain": [], "out_of_audit": []
    }  # fmt: skip
    for u in identity["products"]:
        if not u["ingredients"]:
            red = "no_ingredient"
        elif len(u["atc"]) != 7:
            red = "atc_not_7_chars"
        elif u["atc"] not in names:
            red = "who_name_missing"
        else:
            red = None
        if red == "atc_not_7_chars" and u["atc"].startswith(NON_DRUG_ATC_PREFIX):
            drug_class, reason, evidence, titck, step = (
                "out_of_audit",
                "not_a_drug",
                "none",
                [],
                "",
            )
        elif red:
            drug_class, reason, evidence, titck, step = (
                "not_audited",
                red,
                "none",
                [],
                "",
            )
        else:
            titck, step = _titck_ingredients(u["name"], index)
            drug_class, reason, evidence = verdict(
                u["ingredients"], names[u["atc"]], titck, step, dictionary
            )
        kub_evidence = None
        if kub:
            previous = drug_class
            kub_evidence = kub.evidence(u["name"], u["ingredients"], index)
            measurement = kub_measurement.setdefault(drug_class, {})
            measurement[kub_evidence.status] = (
                measurement.get(kub_evidence.status, 0) + 1
            )
            if previous == "consistent":
                manual_decision = (kub_manual or {}).get(u["barcode"])
                save = kub_evidence.status == "different" or (
                    kub_evidence.status == "equal" and kub_evidence.sibling
                )
                if kub_evidence.status == "different" and manual_decision is None:
                    # K71: sınıflanıp onaylanana kadar tutarsız (onay bekliyor); sessizce tutarlı kalmaz
                    drug_class, reason, evidence = (
                        "inconsistent",
                        "kub_mismatch_unclassified",
                        "kub",
                    )
                elif (
                    kub_evidence.status == "different"
                    and manual_decision.mismatch_class == "real_ingredient_error"
                ):
                    drug_class, reason, evidence = (
                        "inconsistent",
                        "kub_ingredient_differs",
                        "kub",
                    )
            elif kub_evidence.status == "equal" and previous in _KUB_VERIFIABLE:
                save = True
                if (
                    previous == "uncertain"
                    and reason == "partial_match"
                    and not kub_evidence.sibling
                    and atc_single_component_in_combination(
                        u["ingredients"], names[u["atc"]], dictionary
                    )
                ):
                    # K90: ATC kombinasyonun bir bileşenini adlandırır, KÜB kümesi ilaclardb'ye eşit
                    drug_class, reason, evidence = "consistent", "", "kub"
                else:
                    drug_class, reason, evidence = "kub_ingredient", "", "kub"
            elif (
                red == "atc_not_7_chars"
                and previous == "not_audited"
                and kub_evidence.status == "out_of_evidence"
            ):
                # K79: KÜB etkeni karşılaştırılamaz (bitkisel, biyolojik, aşı)
                save = True
                drug_class, reason, evidence = (
                    "out_of_audit",
                    "kub_out_of_evidence",
                    "kub",
                )
            else:
                save = (
                    previous == "not_audited" and kub_evidence.status != "unreachable"
                )
            if save:
                kub_results.append(
                    KubResult(
                        barcode=u["barcode"],
                        name=u["name"],
                        previous_class=previous,
                        kub=kub_evidence,
                    )
                )
        if m := (marked or {}).get(u["barcode"]):
            if u["ingredients"]:
                raise ValueError(f"etkeni dolu ürün işaretlenemez: {u['barcode']}")
            drug_class = "not_audited" if m.reason == "unsourced" else "out_of_audit"
            reason, evidence = m.reason, "none"
        count[drug_class] += 1
        d = (correction or {}).get(u["barcode"])
        products.append(
            ProductAudit(
                barcode=u["barcode"],
                raw=Audit(
                    consistency_class=drug_class, reason=reason, evidence=evidence,
                    who_name=names.get(u["atc"], group_names.get(u["atc"], "")),
                    titck_ingredient=titck, titck_step=step,
                ),
                corrected=d and _corrected_audit(d, names, group_names, index, dictionary),
            )
        )  # fmt: skip
        if drug_class == "not_audited":
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        if drug_class == "consistent":
            shortcut = shortcut_name(u["ingredients"] + titck)
            key = (
                f"shortcut:{shortcut}" if shortcut
                else evidence if evidence in ("who", "kub") else f"titck:{step}"
            )  # fmt: skip
            if shortcut:
                shortcut_based.setdefault(shortcut, []).append(u["barcode"])
            consistent_evidence[key] = consistent_evidence.get(key, 0) + 1
        if drug_class in items:
            items[drug_class].append(
                ProductResult(
                    barcode=u["barcode"], name=u["name"], atc=u["atc"], ingredients=u["ingredients"],
                    who_name=names.get(u["atc"], group_names.get(u["atc"], "")), reason=reason, evidence=evidence, titck_ingredient=titck, titck_step=step,
                    kub=kub_evidence,
                )
            )  # fmt: skip
    upper = TableMeta(
        table="drug_consistency_audit",
        source="drug_ilaclardb_raw.json ↔ atc_who.json (WHO ATC/DDD Index) ↔ TİTCK KÜB listesi",
        rule_version_date=today or date.today(),
        valid_until=None,
    )
    # Why: complete_atc siniflandir'ı kullanır; modül düzeyinde içe aktarma döngü yaratır
    from rxlab.parsers.atc_complete import complete_atc

    return DrugConsistencyTable(
        meta=upper,
        atc_suggestions=complete_atc(identity, names, group_names),
        counts=count,
        unaudited_reasons=reasons,
        consistent_evidence=consistent_evidence,
        relies_on_shortcut=shortcut_based,
        kub_evidence_available="present" if kub else "none",
        kub_results=kub_results,
        kub_measurement=kub_measurement,
        products=products,
        inconsistent=items["inconsistent"],
        uncertain=items["uncertain"],
        out_of_audit=items["out_of_audit"],
    )


if __name__ == "__main__":
    k, w, t, c = (sys.argv[1:] + [None] * 4)[:4]
    k, w, t, c = (
        k or "rules/archive/drug_ilaclardb_raw.json",
        w or "rules/atc_who.json",
        t or "sources/kub/titck_liste/liste.json",
        c or "rules/archive/drug_consistency_audit.json",
    )
    kub_dir = Path("sources/kub")
    kub = None
    if (kub_dir / "txt").is_dir():
        from rxlab.parsers.kub_evidence import KubSource

        # manifest_dry.json yalnız deneme koşusudur; indirilen belge değil
        manifests = [
            kub_dir / f"{name}.json"
            for name in (
                "manifest",
                "manifest_guncel",
                "manifest_elle",
                "manifest_birlesik",
            )
        ]
        kub = KubSource(manifests, kub_dir / "txt")
    manual_path = Path("rules/archive/drug_kub_mismatch_approved.json")
    kub_manual = (
        {
            x.barcode: x
            for x in KubMismatchManualTable.model_validate_json(
                manual_path.read_text(encoding="utf-8")
            ).decisions
        }
        if manual_path.is_file()
        else None
    )
    correction_path = Path("rules/archive/drug_ingredient_correction_approved.json")
    correction = {
        x.barcode: x
        for x in DrugCorrectionTable.model_validate_json(
            correction_path.read_text(encoding="utf-8")
        ).corrections
    }
    marked = {
        x.barcode: x
        for x in DrugUnsourcedTable.model_validate_json(
            Path("rules/archive/drug_unsourced_approved.json").read_text(
                encoding="utf-8"
            )
        ).products
    }
    table = audit(
        json.loads(Path(k).read_text(encoding="utf-8")),
        json.loads(Path(w).read_text(encoding="utf-8")),
        json.loads(Path(t).read_text(encoding="utf-8"))["data"],
        kub=kub,
        kub_manual=kub_manual,
        correction=correction,
        marked=marked,
    )
    Path(c).write_text(
        json.dumps(table.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    pending = sum(u.reason == "kub_mismatch_unclassified" for u in table.inconsistent)
    print(
        table.counts,
        table.unaudited_reasons,
        f"kub_evidence: {table.kub_evidence_available}",
    )
    print(f"KÜB farklı, elle tabloda yok (onay bekliyor): {pending}")
