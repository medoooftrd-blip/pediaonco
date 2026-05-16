import json

CONCEPT_MAPS = {
    "Chimiothérapie": {
        "title": "Chimiothérapie",
        "emoji": "💊",
        "color": "#2563EB",
        "nodes": [
            {
                "label": "Objectifs",
                "color": "#3B82F6",
                "icon": "🎯",
                "items": [
                    "Curative : éliminer complètement le cancer",
                    "Adjuvante : après chirurgie pour cellules résiduelles",
                    "Néoadjuvante : avant chirurgie pour réduire la tumeur",
                    "Consolidation : renforcer la rémission",
                    "D'induction : première ligne pour obtenir rémission",
                    "De maintenance : doses faibles sur longue période",
                    "Palliative : soulager les symptômes et prolonger la survie",
                ],
                "details": "La chimiothérapie peut avoir plusieurs objectifs selon le stade et le type de cancer. Le traitement curatif vise à éliminer complètement le cancer (ex: Cisplatine pour cancers testiculaires). La chimiothérapie adjuvante est administrée après la chirurgie pour détruire les cellules résiduelles (ex: Docétaxel, 5-FU). La néoadjuvante est donnée avant la chirurgie pour réduire la taille tumorale (ex: Paclitaxel). La consolidation renforce la rémission après un traitement initial (ex: Cytarabine). La maintenance utilise des doses faibles sur longue période pour prévenir les rechutes. Enfin, la palliative vise à soulager les symptômes et prolonger la survie sans viser la guérison."
            },
            {
                "label": "Voies d'administration",
                "color": "#059669",
                "icon": "💉",
                "items": [
                    "Intraveineuse (IV) : la plus fréquente, bolus ou perfusion",
                    "Orale : gélules ou comprimés (ex: Capécitabine)",
                    "Intrathécale : directement dans le LCR",
                    "Intra-artérielle : dans l'artère irriguant la tumeur",
                    "Intrapéritonéale : dans la cavité péritonéale",
                    "Sous-cutanée / intramusculaire : moins fréquente",
                    "Locale / topique : crème (ex: 5-FU carcinomes cutanés)",
                ],
                "details": "Le choix de la voie d'administration dépend du type de cancer, du médicament, et de l'état du patient. La voie intraveineuse est la plus fréquente, administrée en bolus ou en perfusion continue. La voie orale (gélules ou comprimés) offre plus d'autonomie au patient (ex: Capécitabine). La voie intrathécale permet d'atteindre le liquide céphalo-rachidien, notamment pour les leucémies (Méthotrexate intrathécal). Les voies intra-artérielle et intrapéritonéale sont réservées à des indications spécifiques (tumeur localisée, cancers ovariens)."
            },
            {
                "label": "Effets indésirables",
                "color": "#D97706",
                "icon": "⚠️",
                "items": [
                    "Neutropénie (↓ globules blancs) → risque infectieux",
                    "Anémie (↓ globules rouges) → fatigue, pâleur",
                    "Thrombopénie (↓ plaquettes) → risque hémorragique",
                    "Nausées et vomissements",
                    "Mucite / stomatite (inflammation buccale)",
                    "Alopécie (perte de cheveux) — réversible",
                    "Fatigue intense, néphrotoxicité, hépatotoxicité",
                ],
                "details": "Les effets indésirables des cytotoxiques touchent principalement les cellules saines à division rapide. Sur le plan hématologique : neutropénie (risque infectieux majeur, prévention par hygiène et masque), anémie (fatigue, pâleur, transfusion si sévère), thrombopénie (risque hémorragique, transfusion plaquettaire si critique). Les effets digestifs incluent nausées et vomissements (prophylaxie par ondansétron), mucite, diarrhée ou constipation. L'alopécie est réversible à l'arrêt du traitement. La fatigue intense est fréquente. Certaines molécules sont néphrotoxiques, hépatotoxiques ou cardiotoxiques."
            },
            {
                "label": "Prévention soignant",
                "color": "#DC2626",
                "icon": "🛡️",
                "items": [
                    "Gants nitrile : changer toutes les 30 min max",
                    "Masque FFP3 + surblouse + lunettes de protection",
                    "Travail sous hotte à flux laminaire (PCH)",
                    "Femmes enceintes : éviter TOTALEMENT",
                    "Formation obligatoire avant manipulation",
                ],
                "details": "La manipulation des cytotoxiques expose les soignants à des risques cutanés, allergiques et reproductifs. Les gants en nitrile doivent être changés toutes les 30 minutes maximum ou immédiatement en cas de déchirure. Le port d'un masque FFP3, d'une surblouse et de lunettes de protection est obligatoire. La préparation doit se faire sous hotte à flux laminaire (PCH). Les femmes enceintes ou en projet de grossesse doivent éviter TOTALEMENT la manipulation des cytotoxiques. Une formation obligatoire du personnel est requise avant toute manipulation."
            },
            {
                "label": "Checklist pré-admin",
                "color": "#7C3AED",
                "icon": "✅",
                "items": [
                    "Vérification identité patient (nom, prénom, date naissance)",
                    "Contrôle du poids et taille (calcul de dose)",
                    "Résultats biologiques : NFS, fonctions hépatique/rénale",
                    "Vérification de la perméabilité du cathéter",
                    "Double vérification médicament, dose, voie, heure",
                ],
                "details": "Avant d'administrer une chimiothérapie, une checklist rigoureuse est obligatoire. Vérifier l'identité du patient (nom, prénom, date de naissance). Contrôler le poids et la taille pour le calcul précis de la dose. Les résultats biologiques (NFS, fonctions hépatique et rénale) doivent être à jour. La perméabilité du cathéter doit être vérifiée. Enfin, une double vérification du médicament, de la dose, de la voie et de l'heure d'administration doit être effectuée par deux soignants selon le protocole."
            },
            {
                "label": "Exposition accidentelle",
                "color": "#0891B2",
                "icon": "🚨",
                "items": [
                    "Contact cutané : rincer eau + savon 15 min",
                    "Projection oculaire : rincer 15 min sérum phy.",
                    "Aérosolisation : quitter la zone immédiatement",
                    "Consulter un médecin sans délai",
                    "Déclarer l'accident d'exposition",
                ],
                "details": "En cas de contact cutané, rincer immédiatement à l'eau et au savon pendant au moins 15 minutes, puis consulter un médecin sans délai et déclarer l'accident. Pour une projection oculaire, rincer abondamment à l'eau ou au sérum physiologique pendant 15 minutes et consulter un ophtalmologue en urgence. En cas d'aérosolisation ou inhalation, quitter immédiatement la zone contaminée, retirer les vêtements contaminés et consulter un médecin. Tout accident doit être déclaré officiellement."
            },
        ]
    },
    "CVC": {
        "title": "Cathéter Veineux Central",
        "emoji": "🩹",
        "color": "#059669",
        "nodes": [
            {
                "label": "Définition",
                "color": "#10B981",
                "icon": "📋",
                "items": [
                    "Dispositif inséré dans une veine centrale",
                    "Extrémité à la jonction VCS / oreillette droite",
                    "Permet : chimio, nutrition, surveillance PVC",
                    "Voies : proximale (18G), médiane (18G), distale (16G)",
                ],
                "details": "Le cathéter veineux central (CVC) est inséré dans une veine centrale (veine cave supérieure, veine jugulaire, veine sous-clavière). Son extrémité se situe à la jonction de la veine cave supérieure et de l'oreillette droite. Il permet l'administration de chimiothérapie, de liquides, de nutrition parentérale, et la surveillance de la pression veineuse centrale (PVC). Le cathéter trilumière comprend : voie proximale (18G - 1,2 ml) pour prélèvements et solutés standard, voie médiane (18G - 1,0 ml) pour médicaments et perfusions continues, voie distale (16G - 0,6 ml) pour la PVC, l'hydratation lourde, la transfusion et les cytostatiques."
            },
            {
                "label": "Indications",
                "color": "#3B82F6",
                "icon": "📌",
                "items": [
                    "Chimiothérapie sur longue durée",
                    "Solutés hypertoniques ou irritants",
                    "Nutrition parentérale prolongée",
                    "Surveillance de la PVC",
                    "Transfusions répétées",
                    "Prélèvements sanguins fréquents",
                    "Accès veineux difficile",
                ],
                "details": "Le CVC est indiqué pour la chimiothérapie au long cours (plusieurs cycles), l'administration de solutés hypertoniques ou irritants pour les veines périphériques, la nutrition parentérale prolongée, la surveillance hémodynamique par mesure de la PVC, les transfusions répétées, les prélèvements sanguins fréquents, et chez les patients présentant un accès veineux difficile."
            },
            {
                "label": "Contre-indications",
                "color": "#DC2626",
                "icon": "🚫",
                "items": [
                    "Infection locale au site d'insertion",
                    "Thrombose veineuse au site d'insertion",
                    "Trouble coagulation (INR > 3, Plaq < 50 000)",
                    "Allergie connue au matériel",
                    "Anatomie veineuse défavorable",
                ],
                "details": "Les contre-indications à la pose d'un CVC incluent : une infection locale au site d'insertion, une thrombose veineuse profonde au site d'insertion, un trouble sévère de la coagulation (INR > 3, plaquettes < 50 000), une allergie connue au matériel (latex, antiseptique), et une anatomie veineuse défavorable."
            },
            {
                "label": "Complications",
                "color": "#D97706",
                "icon": "⚠️",
                "items": [
                    "Infection : locale ou systémique (bactériémie)",
                    "Obstruction : caillot, fibrine, précipité",
                    "Embolie gazeuse : rare mais mortelle",
                    "Thrombose veineuse",
                ],
                "details": "L'infection est la complication la plus fréquente et la plus grave. Elle peut être locale (site d'insertion) ou systémique (bactériémie). La prévention repose sur une asepsie rigoureuse et un pansement étanche. L'obstruction est causée par un caillot, de la fibrine ou un précipité médicamenteux. Sa prévention : rinçage pulsé au NaCl 0,9% (10-20 ml) avant/après chaque utilisation. L'embolie gazeuse est rare mais potentiellement mortelle ; la prévention consiste à clamper le cathéter lors des changements de lignes. La thrombose veineuse se manifeste par une douleur, un œdème du membre et une circulation collatérale."
            },
            {
                "label": "Pansement",
                "color": "#7C3AED",
                "icon": "🩹",
                "items": [
                    "Transparent : changement tous les 8 jours",
                    "Gaze : changement tous les 2 jours",
                    "Changement immédiat si décollé ou souillé",
                    "Technique : asepsie stricte, gants stériles",
                    "Antisepsie : Chlorhexidine ou Bétadine alcoolique",
                ],
                "details": "Le pansement transparent est changé tous les 8 jours (sauf si décollé, humide ou souillé → changement immédiat). Le pansement non transparent (gaze) est changé tous les 2 jours. La technique de changement comprend : lavage des mains et port de gants stériles, retrait délicat de l'ancien pansement, inspection du site (rougeur, écoulement, douleur), antisepsie cutanée à la Chlorhexidine alcoolique ou à la Bétadine alcoolique, application du nouveau pansement stérile transparent, et datage du pansement. Les lignes de perfusion sont changées tous les 4 jours (toutes les 24h pour l'alimentation parentérale)."
            },
            {
                "label": "Recommandations",
                "color": "#0891B2",
                "icon": "💡",
                "items": [
                    "Toujours vérifier le reflux sanguin avant administration",
                    "Rincer NaCl 0,9% (10 ml min) entre chaque médicament",
                    "Rinçage pulsé push-pause pour créer des turbulences",
                    "Clamper le cathéter lors du retrait de la seringue",
                    "Changer bouchons 1x/semaine",
                    "Surveiller signes infectieux (fièvre, frissons)",
                ],
                "details": "Toujours vérifier le reflux sanguin avant toute administration. Rincer au NaCl 0,9% (minimum 10 ml) entre chaque médicament incompatible. Utiliser la technique de rinçage pulsé (push-pause) pour créer des turbulences et nettoyer efficacement la lumière du cathéter. Clamper le cathéter lors du retrait de la seringue pour éviter le reflux et l'embolie gazeuse. Changer les bouchons obturateurs à chaque changement de ligne ou au minimum 1x/semaine. Surveiller quotidiennement le site de sortie et les signes infectieux (fièvre, frissons). Former le patient et sa famille aux gestes d'hygiène de base."
            },
        ]
    },
    "CCI": {
        "title": "Chambre à Cathéter Implantable",
        "emoji": "💉",
        "color": "#D97706",
        "nodes": [
            {
                "label": "Anatomie",
                "color": "#F59E0B",
                "icon": "🔬",
                "items": [
                    "Réservoir titane/inox + septum silicone auto-obturant",
                    "Cathéter silicone/polyuréthane",
                    "Extrémité : veine cave supérieure",
                    "Implantée sous peau (région pectorale)",
                    "Avantages : pas de pansement, discrète",
                ],
                "details": "La CCI (ou PAC - Port-à-Cath) est composée d'un réservoir en titane ou acier inoxydable surmonté d'un septum en silicone auto-obturant, et d'un cathéter en silicone ou polyuréthane dont l'extrémité se trouve dans la veine cave supérieure. Elle est implantée sous la peau en région pectorale lors d'une intervention chirurgicale brève. Avantages : pas de pansement externe (diminution du risque infectieux), discrète, liberté de mouvement entre les utilisations."
            },
            {
                "label": "Indications",
                "color": "#3B82F6",
                "icon": "📌",
                "items": [
                    "Chimiothérapie au long cours (> 3 mois)",
                    "Nutrition parentérale prolongée",
                    "Transfusions sanguines répétées",
                    "Prélèvements sanguins fréquents",
                    "Mauvaise voie veineuse périphérique",
                ],
                "details": "La CCI est indiquée pour les patients nécessitant une chimiothérapie au long cours (plus de 3 mois), une nutrition parentérale prolongée, des transfusions sanguines répétées, des prélèvements sanguins fréquents, ou présentant une mauvaise voie veineuse périphérique."
            },
            {
                "label": "Contre-indications",
                "color": "#DC2626",
                "icon": "🚫",
                "items": [
                    "Infection active non contrôlée",
                    "Coagulopathie sévère",
                    "Allergie au matériel (titane, silicone)",
                    "Thrombose veineuse récente au site",
                    "Patient non compliant",
                ],
                "details": "Les contre-indications à l'implantation d'une CCI sont : une infection active non contrôlée (locale ou systémique), une coagulopathie sévère (trouble de l'hémostase non corrigé), une allergie connue au matériel (titane, silicone), une thrombose veineuse récente au site d'insertion prévu, et un patient non compliant ou ne pouvant pas bénéficier des soins d'entretien réguliers."
            },
            {
                "label": "Pose aiguille Huber",
                "color": "#7C3AED",
                "icon": "💉",
                "items": [
                    "Aiguille de Huber à biseau droit (obligatoire)",
                    "EMLA 1 heure avant la ponction",
                    "Antisepsie centre → périphérie",
                    "Ponction perpendiculaire au septum",
                    "Ressaut (clic) lors de la traversée du septum",
                    "Vérifier reflux + rincer 10 ml NaCl",
                ],
                "details": "Étape 1 : Appliquer la crème anesthésiante (EMLA) 1h avant. Étape 2 : Antisepsie rigoureuse du centre vers la périphérie. Étape 3 : Rincer la tubulure pour purger l'air. Étape 4 : Immobiliser la chambre, introduire l'aiguille de Huber perpendiculairement à la peau - un ressaut (clic) se sent lors de la traversée du septum. Étape 5 : Aspirer doucement pour confirmer le reflux, rincer avec 10 ml de NaCl 0,9% (pousser sans force). Étape 6 : Poser une compresse sous l'ailette et fixer avec un pansement transparent stérile daté."
            },
            {
                "label": "Retrait aiguille",
                "color": "#DC2626",
                "icon": "🚮",
                "items": [
                    "Rincer 20 ml NaCl 0,9% avant retrait",
                    "Pression positive en retirant l'aiguille",
                    "Retrait d'un geste franc et continu",
                    "Compression légère 1-2 minutes",
                    "Éliminer dans le collecteur DASRI",
                ],
                "details": "La procédure de déconnexion : laver les mains et enfiler des gants non stériles. Retirer délicatement le pansement. Nettoyer la zone avec une compresse stérile imbibée d'antiseptique. Rincer au NaCl 0,9% (20 ml) en PRESSION POSITIVE : pousser le sérum tout en retirant l'aiguille. Retirer l'aiguille d'un geste franc et continu. Exercer une compression légère (1-2 min) avec une compresse stérile. Appliquer un pansement compressif si nécessaire. Éliminer l'aiguille dans le collecteur DASRI. Le rinçage en pression positive empêche le reflux de sang dans la chambre lors du retrait."
            },
            {
                "label": "Recommandations",
                "color": "#059669",
                "icon": "💡",
                "items": [
                    "Aiguille de Huber : changer tous les 7 jours max",
                    "Rinçage 20 ml NaCl après chaque utilisation",
                    "Après transfusion : 40 ml NaCl 0,9%",
                    "Inutilisée : rinçage tous les 1 à 3 mois",
                    "Ne jamais forcer en cas d'obstruction",
                    "Surveiller signes d'infection",
                ],
                "details": "L'aiguille de Huber doit être changée tous les 7 jours maximum. Un rinçage systématique avec 20 ml de NaCl 0,9% est nécessaire après chaque utilisation. Après une transfusion sanguine, le rinçage doit être de 40 ml. Entre les cycles de traitement, un rinçage tous les 1 à 3 mois suffit si la CCI n'est pas utilisée. En cas d'obstruction, ne jamais forcer - utiliser héparine ou urokinase sur prescription médicale. Surveiller les signes d'infection : rougeur, chaleur, douleur, écoulement, fièvre inexpliquée. Former le patient aux signes d'alarme et aux soins quotidiens."
            },
        ]
    },
    "Transfusion, Diabète, SNG": {
        "title": "Transfusion, Diabète, SNG",
        "emoji": "🩸",
        "color": "#DC2626",
        "nodes": [
            {
                "label": "Transfusion CGR",
                "color": "#EF4444",
                "icon": "🩸",
                "items": [
                    "Indication : anémie symptomatique (Hb<7-8)",
                    "Dose enfant : 3-4 mL/kg pour ↑ Hb 1g/dL",
                    "Vérifier : identité, groupe ABO/Rh, RAI",
                    "Surveiller constantes vitales",
                    "Complications : fébrile, allergique, OAP",
                ],
                "details": "Les concentrés de globules rouges (CGR) sont indiqués pour l'anémie symptomatique (Hb < 7-8 g/dL selon le terrain), l'hémorragie aiguë, et la drépanocytose. Chez l'enfant, la dose est de 3-4 mL/kg de CGR pour augmenter l'Hb de 1 g/dL. Avant la transfusion : vérifications administratives (prescription, identité, groupe ABO/Rh, RAI), préparation du patient (information, constantes vitales, voie veineuse perméable). Complications possibles : réaction fébrile (arrêter, paracétamol), allergique (antihistaminique IV), choc anaphylactique (adrénaline IM), surcharge volémique/OAP (diurétiques, oxygène)."
            },
            {
                "label": "Transfusion plaquettes",
                "color": "#F59E0B",
                "icon": "🧬",
                "items": [
                    "Indication : thrombopénie hémorragique",
                    "Conservation : température ambiante sous agitation",
                    "Durée : 5-7 jours",
                    "Dose : 0.5-0.7×10¹¹/10 kg",
                    "Efficacité : CCI > 7",
                ],
                "details": "La transfusion de plaquettes est indiquée pour la thrombopénie sévère avec manifestations hémorragiques. Les plaquettes se conservent à température ambiante sous agitation pendant 5-7 jours. Le volume moyen est de 150 mL. La dose recommandée est de 0.5-0.7×10¹¹/10 kg de poids. L'efficacité est évaluée par le Calcul du Rendement Plaquettaire (CCI) : CCI = [NP après Tx - NP avant Tx] x Surface corporelle x 100 / Nombre de plaquettes transfusées. La valeur attendue est > 7."
            },
            {
                "label": "Transfusion plasma",
                "color": "#8B5CF6",
                "icon": "💧",
                "items": [
                    "Conservation à -25°C",
                    "Transfusion dans les 6h après décongélation",
                    "Indication : CIVD (TP < 35-40%)",
                    "Compatibilité ABO inversée",
                ],
                "details": "Le plasma se conserve à -25°C. Après décongélation, il doit être transfusé dans les 6 heures. Indications : CIVD (TP < 35-40%) avec hémorragie active. La compatibilité ABO est inversée par rapport aux CGR : on respecte la compatibilité ABO inversée. Patient AB peut recevoir tout plasma. Patient O ne reçoit que du plasma O."
            },
            {
                "label": "Acidocétose diabétique",
                "color": "#3B82F6",
                "icon": "🆘",
                "items": [
                    "Signes : polyurie, polydipsie, Kussmaul",
                    "Odeur cétonique, confusion, coma",
                    "Bio : glycémie>11, cétonémie>3, pH<7.3",
                    "Traitement : réhydratation + insuline IV",
                    "Objectif : ↓ glycémie 3-5 mmol/L/h",
                ],
                "details": "L'acidocétose diabétique est un trouble métabolique caractérisé par une accumulation excessive de corps cétoniques. Signes cliniques : polyurie, polydipsie, déshydratation, douleurs abdominales, nausées, respiration de Kussmaul, odeur cétonique, confusion voire coma. Examens biologiques : glycémie > 11 mmol/L, cétonémie > 3 mmol/L, pH < 7,3. Prise en charge : monitoring constantes vitales, réhydratation IV (sérum salé 0,9%), insulinothérapie IV (0.05-0.1 UI/kg/h après 1-2h de réhydratation), correction du potassium si K+ < 5,5 mmol/L. Bicarbonates uniquement si pH < 6,9."
            },
            {
                "label": "Insulinothérapie",
                "color": "#059669",
                "icon": "💊",
                "items": [
                    "DQT : 0.3-0.5 UI/kg/j",
                    "40% basale (coucher) + 60% prandiale",
                    "Hypoglycémie < 3.3 mmol/L : sucre oral",
                    "Patient inconscient : 1 ampoule G30% IVD",
                    "Glycémie < 2.2 : 2 ampoules G30% IVD",
                ],
                "details": "La Dose Quotidienne Totale (DQT) est de 0.3-0.5 UI/kg/j. Répartition : 40% en insuline basale (au coucher) et 60% en insuline prandiale (20% par repas). Le Facteur de Sensibilité à l'Insuline (FSI) chez l'enfant (5-12 ans) est FSI = 80-150/DQT. Conduite devant une hypoglycémie : glycémie < 3.3 mmol/L (0.6 g/L) chez un patient conscient → administration orale de sucre (3 morceaux ou 20 cl de jus de fruit), contrôle à 15 min. Patient inconscient (glycémie 2.2-3.3) → 1 ampoule G30% IVD. Glycémie < 2.2 → 2 ampoules G30% IVD. Si persistance → prévenir USI."
            },
            {
                "label": "Sonde Gastrique",
                "color": "#0891B2",
                "icon": "🩺",
                "items": [
                    "Indications : alimentation, lavage, siphonnage",
                    "CI absolues : fracture base du crâne, massif facial",
                    "Technique : distance Nez-Lobe-Nombril",
                    "Vérification : PAS d'insufflation d'air",
                    "Surveillance : obstruction, escarre, douleur",
                ],
                "details": "La sonde gastrique (SNG) est indiquée pour l'alimentation entérale, le lavage gastrique, le siphonnage (décubitus latéral gauche), l'aspiration des sécrétions gastriques, la vidange de l'estomac et la réhydratation quand la voie per-os est difficile. Contre-indications absolues : traumatisme crânien avec suspicion de fracture de la base du crâne, fracture du massif facial sévère, obstruction nasale bilatérale, perforation digestive haute, hémorragie digestive sévère non contrôlée. Technique : mesurer la distance Nez-Lobe de l'oreille-Nombril, lubrifier, introduire perpendiculairement, demander de déglutir. Ne PAS utiliser l'insufflation d'air avec auscultation (technique inefficace). En cas de doute → contrôle radiologique. Surveillance : vérifier l'emplacement quotidiennement, rincer après chaque utilisation, position demi-assise pendant la nutrition et 2h après, soins de bouche réguliers."
            },
        ]
    },
}

def get_data(module_name):
    data = CONCEPT_MAPS.get(module_name)
    try:
        from database import get_concept_map_by_module
        row = get_concept_map_by_module(module_name)
        if row:
            nodes = json.loads(row["nodes_data"]) if isinstance(row["nodes_data"], str) else row["nodes_data"]
            if nodes:
                data = {
                    "title": row["title"],
                    "emoji": row["emoji"] or "📚",
                    "color": row["color"] or "#2563EB",
                    "nodes": nodes,
                }
    except Exception:
        pass
    return data

def get_all_module_names():
    names = list(CONCEPT_MAPS.keys())
    try:
        from database import get_teacher_concept_maps
        for row in get_teacher_concept_maps():
            if row["module_name"] not in names:
                names.append(row["module_name"])
    except Exception:
        pass
    return names
