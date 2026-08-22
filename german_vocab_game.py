#!/usr/bin/env python3
"""
German -> English vocabulary quiz.

Shows a German word from a list of ~500 common words and asks for the
English translation. Spelling mistakes are forgiven, including common
substitutions for German special characters (ä, ö, ü, ß) in case they
show up in your typing.

Progress is saved per user: words you translate correctly are removed
from your pool so they stop appearing, and each session's score is
recorded so you can see your accuracy trend over time.
"""

import json
import os
import random
import sys
import time
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vocab_progress.json")
ROUND_SIZE = 20

CONFETTI_COLORS = ["\033[91m", "\033[92m", "\033[93m", "\033[94m", "\033[95m", "\033[96m"]
CONFETTI_RESET = "\033[0m"
CONFETTI_CHARS = ["*", "+", "o", ".", "x", "~"]

# ---------------------------------------------------------------------------
# Word list: (German word, [accepted English translations])
# Covers ~500 of the most common German words: function words, pronouns,
# numbers, time words, family, body, food, colors, adjectives, verbs, and
# everyday nouns.
# ---------------------------------------------------------------------------

WORDS = [
    # --- Pronouns ---
    ("ich", ["i"]),
    ("du", ["you"]),
    ("er", ["he"]),
    ("sie", ["she", "they"]),
    ("es", ["it"]),
    ("wir", ["we"]),
    ("ihr", ["you all", "you (plural)"]),
    ("Sie", ["you (formal)"]),
    ("mich", ["me"]),
    ("dich", ["you"]),
    ("ihn", ["him"]),
    ("uns", ["us"]),
    ("euch", ["you (plural, object)"]),
    ("mir", ["to me", "me"]),
    ("dir", ["to you", "you"]),
    ("ihm", ["to him", "him"]),
    ("ihnen", ["to them", "them"]),
    ("mein", ["my"]),
    ("dein", ["your"]),
    ("sein", ["his", "its"]),
    ("unser", ["our"]),
    ("euer", ["your (plural)"]),
    ("wer", ["who"]),
    ("was", ["what"]),
    ("wo", ["where"]),
    ("wann", ["when"]),
    ("warum", ["why"]),
    ("wie", ["how"]),
    ("welche", ["which"]),
    ("man", ["one", "you (general)", "people"]),
    ("jemand", ["someone"]),
    ("niemand", ["nobody", "no one"]),
    ("etwas", ["something"]),
    ("nichts", ["nothing"]),
    ("alles", ["everything"]),
    ("jeder", ["everyone", "each"]),
    ("dieser", ["this"]),
    ("jener", ["that"]),

    # --- Articles / determiners ---
    ("der", ["the"]),
    ("die", ["the"]),
    ("das", ["the", "that"]),
    ("ein", ["a", "an", "one"]),
    ("eine", ["a", "an"]),
    ("kein", ["no", "not a"]),
    ("alle", ["all"]),
    ("manche", ["some"]),
    ("einige", ["some", "a few"]),
    ("viele", ["many"]),
    ("wenige", ["few"]),
    ("beide", ["both"]),

    # --- Conjunctions ---
    ("und", ["and"]),
    ("oder", ["or"]),
    ("aber", ["but"]),
    ("sondern", ["but rather"]),
    ("denn", ["because", "for"]),
    ("weil", ["because"]),
    ("dass", ["that"]),
    ("wenn", ["if", "when"]),
    ("obwohl", ["although"]),
    ("während", ["while", "during"]),
    ("bevor", ["before"]),
    ("nachdem", ["after"]),
    ("damit", ["so that"]),
    ("also", ["so", "therefore"]),
    ("sowohl", ["as well as"]),

    # --- Prepositions ---
    ("in", ["in"]),
    ("an", ["at", "on"]),
    ("auf", ["on", "onto"]),
    ("für", ["for"]),
    ("von", ["from", "of"]),
    ("zu", ["to"]),
    ("mit", ["with"]),
    ("bei", ["at", "with", "near"]),
    ("nach", ["after", "to"]),
    ("aus", ["out of", "from"]),
    ("über", ["over", "about"]),
    ("unter", ["under"]),
    ("vor", ["before", "in front of"]),
    ("hinter", ["behind"]),
    ("neben", ["next to", "beside"]),
    ("zwischen", ["between"]),
    ("durch", ["through"]),
    ("gegen", ["against"]),
    ("ohne", ["without"]),
    ("um", ["around", "at"]),
    ("seit", ["since"]),
    ("trotz", ["despite"]),
    ("außer", ["except"]),
    ("innerhalb", ["inside", "within"]),
    ("außerhalb", ["outside"]),

    # --- Adverbs ---
    ("nicht", ["not"]),
    ("auch", ["also", "too"]),
    ("nur", ["only", "just"]),
    ("noch", ["still", "yet"]),
    ("schon", ["already"]),
    ("sehr", ["very"]),
    ("immer", ["always"]),
    ("nie", ["never"]),
    ("oft", ["often"]),
    ("manchmal", ["sometimes"]),
    ("selten", ["rarely"]),
    ("hier", ["here"]),
    ("dort", ["there"]),
    ("da", ["there", "since"]),
    ("jetzt", ["now"]),
    ("bald", ["soon"]),
    ("gleich", ["right away", "equal"]),
    ("wieder", ["again"]),
    ("vielleicht", ["maybe", "perhaps"]),
    ("wirklich", ["really"]),
    ("natürlich", ["of course", "naturally"]),
    ("besonders", ["especially"]),
    ("ziemlich", ["quite", "rather"]),
    ("genug", ["enough"]),
    ("fast", ["almost"]),
    ("zusammen", ["together"]),
    ("überall", ["everywhere"]),
    ("irgendwo", ["somewhere"]),
    ("nirgendwo", ["nowhere"]),
    ("draußen", ["outside"]),
    ("drinnen", ["inside"]),
    ("oben", ["above", "upstairs"]),
    ("unten", ["below", "downstairs"]),
    ("links", ["left"]),
    ("rechts", ["right"]),
    ("geradeaus", ["straight ahead"]),
    ("plötzlich", ["suddenly"]),
    ("langsam", ["slowly"]),
    ("schnell", ["fast", "quickly"]),

    # --- Common verbs ---
    ("sein", ["to be"]),
    ("haben", ["to have"]),
    ("werden", ["to become", "to get"]),
    ("können", ["can", "to be able to"]),
    ("müssen", ["must", "to have to"]),
    ("wollen", ["to want"]),
    ("sollen", ["should", "to be supposed to"]),
    ("dürfen", ["may", "to be allowed to"]),
    ("mögen", ["to like"]),
    ("machen", ["to make", "to do"]),
    ("tun", ["to do"]),
    ("gehen", ["to go"]),
    ("kommen", ["to come"]),
    ("sehen", ["to see"]),
    ("wissen", ["to know"]),
    ("kennen", ["to know", "to be acquainted with"]),
    ("sagen", ["to say", "to tell"]),
    ("sprechen", ["to speak", "to talk"]),
    ("reden", ["to talk", "to speak"]),
    ("geben", ["to give"]),
    ("nehmen", ["to take"]),
    ("finden", ["to find"]),
    ("denken", ["to think"]),
    ("glauben", ["to believe", "to think"]),
    ("bleiben", ["to stay", "to remain"]),
    ("lassen", ["to let", "to leave"]),
    ("stehen", ["to stand"]),
    ("liegen", ["to lie", "to be located"]),
    ("sitzen", ["to sit"]),
    ("bringen", ["to bring"]),
    ("fragen", ["to ask"]),
    ("antworten", ["to answer", "to reply"]),
    ("brauchen", ["to need", "to require"]),
    ("spielen", ["to play"]),
    ("arbeiten", ["to work"]),
    ("leben", ["to live"]),
    ("wohnen", ["to live", "to reside"]),
    ("lernen", ["to learn"]),
    ("studieren", ["to study"]),
    ("verstehen", ["to understand"]),
    ("hören", ["to hear", "to listen"]),
    ("lesen", ["to read"]),
    ("schreiben", ["to write"]),
    ("essen", ["to eat"]),
    ("trinken", ["to drink"]),
    ("schlafen", ["to sleep"]),
    ("aufwachen", ["to wake up"]),
    ("kaufen", ["to buy", "to purchase"]),
    ("verkaufen", ["to sell"]),
    ("bezahlen", ["to pay"]),
    ("kosten", ["to cost"]),
    ("öffnen", ["to open"]),
    ("schließen", ["to close", "to shut"]),
    ("beginnen", ["to begin", "to start"]),
    ("anfangen", ["to start", "to begin"]),
    ("enden", ["to end", "to finish"]),
    ("aufhören", ["to stop"]),
    ("helfen", ["to help", "to assist"]),
    ("lieben", ["to love"]),
    ("hassen", ["to hate"]),
    ("zeigen", ["to show", "to display"]),
    ("versuchen", ["to try", "to attempt"]),
    ("warten", ["to wait"]),
    ("laufen", ["to run", "to walk"]),
    ("fahren", ["to drive", "to go (by vehicle)"]),
    ("fliegen", ["to fly"]),
    ("reisen", ["to travel"]),
    ("kochen", ["to cook"]),
    ("waschen", ["to wash"]),
    ("putzen", ["to clean"]),
    ("tragen", ["to carry", "to wear"]),
    ("treffen", ["to meet"]),
    ("rufen", ["to call", "to shout"]),
    ("anrufen", ["to call (phone)"]),
    ("erklären", ["to explain"]),
    ("erzählen", ["to tell"]),
    ("vergessen", ["to forget"]),
    ("erinnern", ["to remember", "to recall"]),
    ("entscheiden", ["to decide"]),
    ("ändern", ["to change"]),
    ("wechseln", ["to change", "to switch"]),
    ("benutzen", ["to use"]),
    ("verwenden", ["to use"]),
    ("erreichen", ["to reach", "to achieve"]),
    ("gewinnen", ["to win"]),
    ("verlieren", ["to lose"]),
    ("kämpfen", ["to fight"]),
    ("schützen", ["to protect", "to defend"]),
    ("retten", ["to save", "to rescue"]),
    ("töten", ["to kill"]),
    ("sterben", ["to die"]),
    ("wachsen", ["to grow"]),
    ("bauen", ["to build", "to construct"]),
    ("zerstören", ["to destroy"]),
    ("reparieren", ["to repair", "to fix"]),
    ("fallen", ["to fall"]),
    ("fangen", ["to catch"]),
    ("werfen", ["to throw"]),
    ("ziehen", ["to pull"]),
    ("drücken", ["to push", "to press"]),
    ("halten", ["to hold", "to stop"]),
    ("bewegen", ["to move"]),
    ("springen", ["to jump", "to leap"]),
    ("tanzen", ["to dance"]),
    ("singen", ["to sing"]),
    ("lachen", ["to laugh"]),
    ("weinen", ["to cry", "to weep"]),
    ("lächeln", ["to smile"]),
    ("küssen", ["to kiss"]),
    ("umarmen", ["to hug", "to embrace"]),
    ("existieren", ["to exist"]),
    ("passieren", ["to happen", "to occur"]),
    ("scheinen", ["to seem", "to shine"]),
    ("fühlen", ["to feel"]),
    ("riechen", ["to smell"]),
    ("schmecken", ["to taste"]),
    ("berühren", ["to touch"]),
    ("gehören", ["to belong"]),
    ("existiert", ["exists"]),
    ("interessieren", ["to interest"]),
    ("überraschen", ["to surprise"]),
    ("entspannen", ["to relax", "to unwind"]),

    # --- Numbers ---
    ("null", ["zero"]),
    ("eins", ["one"]),
    ("zwei", ["two"]),
    ("drei", ["three"]),
    ("vier", ["four"]),
    ("fünf", ["five"]),
    ("sechs", ["six"]),
    ("sieben", ["seven"]),
    ("acht", ["eight"]),
    ("neun", ["nine"]),
    ("zehn", ["ten"]),
    ("elf", ["eleven"]),
    ("zwölf", ["twelve"]),
    ("dreizehn", ["thirteen"]),
    ("vierzehn", ["fourteen"]),
    ("fünfzehn", ["fifteen"]),
    ("zwanzig", ["twenty"]),
    ("dreißig", ["thirty"]),
    ("vierzig", ["forty"]),
    ("fünfzig", ["fifty"]),
    ("sechzig", ["sixty"]),
    ("siebzig", ["seventy"]),
    ("achtzig", ["eighty"]),
    ("neunzig", ["ninety"]),
    ("hundert", ["hundred"]),
    ("tausend", ["thousand"]),
    ("million", ["million"]),
    ("erste", ["first"]),
    ("zweite", ["second"]),
    ("dritte", ["third"]),
    ("letzte", ["last"]),

    # --- Time ---
    ("Zeit", ["time"]),
    ("Tag", ["day"]),
    ("Woche", ["week"]),
    ("Monat", ["month"]),
    ("Jahr", ["year"]),
    ("Stunde", ["hour"]),
    ("Minute", ["minute"]),
    ("Sekunde", ["second"]),
    ("heute", ["today"]),
    ("morgen", ["tomorrow"]),
    ("gestern", ["yesterday"]),
    ("übermorgen", ["day after tomorrow"]),
    ("vorgestern", ["day before yesterday"]),
    ("Morgen", ["morning"]),
    ("Mittag", ["noon"]),
    ("Abend", ["evening"]),
    ("Nacht", ["night"]),
    ("Wochenende", ["weekend"]),
    ("Montag", ["Monday"]),
    ("Dienstag", ["Tuesday"]),
    ("Mittwoch", ["Wednesday"]),
    ("Donnerstag", ["Thursday"]),
    ("Freitag", ["Friday"]),
    ("Samstag", ["Saturday"]),
    ("Sonntag", ["Sunday"]),
    ("Januar", ["January"]),
    ("Februar", ["February"]),
    ("März", ["March"]),
    ("April", ["April"]),
    ("Mai", ["May"]),
    ("Juni", ["June"]),
    ("Juli", ["July"]),
    ("August", ["August"]),
    ("September", ["September"]),
    ("Oktober", ["October"]),
    ("November", ["November"]),
    ("Dezember", ["December"]),
    ("Frühling", ["spring"]),
    ("Sommer", ["summer"]),
    ("Herbst", ["autumn", "fall"]),
    ("Winter", ["winter"]),

    # --- Family ---
    ("Familie", ["family"]),
    ("Mutter", ["mother", "mom"]),
    ("Vater", ["father", "dad"]),
    ("Eltern", ["parents"]),
    ("Bruder", ["brother"]),
    ("Schwester", ["sister"]),
    ("Kind", ["child", "kid"]),
    ("Sohn", ["son"]),
    ("Tochter", ["daughter"]),
    ("Großmutter", ["grandmother"]),
    ("Großvater", ["grandfather"]),
    ("Mann", ["man", "husband"]),
    ("Frau", ["woman", "wife"]),
    ("Freund", ["friend (male)", "boyfriend"]),
    ("Freundin", ["friend (female)", "girlfriend"]),
    ("Onkel", ["uncle"]),
    ("Tante", ["aunt"]),
    ("Cousin", ["cousin (male)"]),
    ("Baby", ["baby"]),
    ("Ehemann", ["husband"]),
    ("Ehefrau", ["wife"]),

    # --- Body ---
    ("Kopf", ["head"]),
    ("Auge", ["eye"]),
    ("Ohr", ["ear"]),
    ("Nase", ["nose"]),
    ("Mund", ["mouth"]),
    ("Hand", ["hand"]),
    ("Arm", ["arm"]),
    ("Bein", ["leg"]),
    ("Fuß", ["foot"]),
    ("Herz", ["heart"]),
    ("Haar", ["hair"]),
    ("Finger", ["finger"]),
    ("Zahn", ["tooth"]),
    ("Rücken", ["back"]),
    ("Bauch", ["belly", "stomach"]),
    ("Hals", ["neck", "throat"]),
    ("Gesicht", ["face"]),
    ("Haut", ["skin"]),
    ("Blut", ["blood"]),
    ("Knochen", ["bone"]),

    # --- Food ---
    ("Essen", ["food", "meal"]),
    ("Brot", ["bread"]),
    ("Wasser", ["water"]),
    ("Milch", ["milk"]),
    ("Kaffee", ["coffee"]),
    ("Tee", ["tea"]),
    ("Saft", ["juice"]),
    ("Apfel", ["apple"]),
    ("Banane", ["banana"]),
    ("Ei", ["egg"]),
    ("Fleisch", ["meat"]),
    ("Fisch", ["fish"]),
    ("Gemüse", ["vegetables"]),
    ("Obst", ["fruit"]),
    ("Salz", ["salt"]),
    ("Zucker", ["sugar"]),
    ("Butter", ["butter"]),
    ("Käse", ["cheese"]),
    ("Suppe", ["soup"]),
    ("Reis", ["rice"]),
    ("Kartoffel", ["potato"]),
    ("Wein", ["wine"]),
    ("Bier", ["beer"]),
    ("Kuchen", ["cake"]),
    ("Schokolade", ["chocolate"]),
    ("Frühstück", ["breakfast"]),
    ("Mittagessen", ["lunch"]),
    ("Abendessen", ["dinner"]),

    # --- Colors ---
    ("rot", ["red"]),
    ("blau", ["blue"]),
    ("grün", ["green"]),
    ("gelb", ["yellow"]),
    ("schwarz", ["black"]),
    ("weiß", ["white"]),
    ("braun", ["brown"]),
    ("grau", ["gray", "grey"]),
    ("orange", ["orange"]),
    ("rosa", ["pink"]),
    ("lila", ["purple", "violet"]),
    ("Farbe", ["color", "colour"]),

    # --- Adjectives ---
    ("gut", ["good", "fine"]),
    ("schlecht", ["bad", "poor"]),
    ("groß", ["big", "tall", "large"]),
    ("klein", ["small", "little"]),
    ("neu", ["new"]),
    ("alt", ["old"]),
    ("jung", ["young"]),
    ("schön", ["beautiful", "nice", "pretty"]),
    ("hässlich", ["ugly", "unattractive"]),
    ("heiß", ["hot"]),
    ("kalt", ["cold", "chilly"]),
    ("warm", ["warm"]),
    ("kühl", ["cool"]),
    ("hoch", ["high", "tall"]),
    ("niedrig", ["low"]),
    ("lang", ["long"]),
    ("kurz", ["short"]),
    ("breit", ["wide", "broad"]),
    ("schmal", ["narrow"]),
    ("schwer", ["heavy", "difficult"]),
    ("leicht", ["light", "easy"]),
    ("stark", ["strong", "powerful"]),
    ("schwach", ["weak"]),
    ("reich", ["rich", "wealthy"]),
    ("arm", ["poor"]),
    ("glücklich", ["happy", "glad"]),
    ("traurig", ["sad", "unhappy"]),
    ("müde", ["tired", "sleepy"]),
    ("hungrig", ["hungry"]),
    ("durstig", ["thirsty"]),
    ("wichtig", ["important", "significant"]),
    ("einfach", ["simple", "easy"]),
    ("schwierig", ["difficult", "hard"]),
    ("richtig", ["correct", "right"]),
    ("falsch", ["wrong", "false"]),
    ("sauber", ["clean"]),
    ("schmutzig", ["dirty", "filthy"]),
    ("voll", ["full"]),
    ("leer", ["empty"]),
    ("offen", ["open"]),
    ("geschlossen", ["closed", "shut"]),
    ("laut", ["loud"]),
    ("leise", ["quiet", "silent"]),
    ("teuer", ["expensive", "pricey"]),
    ("billig", ["cheap", "inexpensive"]),
    ("nah", ["near", "close"]),
    ("weit", ["far", "distant"]),
    ("hart", ["hard"]),
    ("weich", ["soft"]),
    ("frei", ["free"]),
    ("gefährlich", ["dangerous", "risky"]),
    ("sicher", ["safe", "sure", "certain"]),
    ("gesund", ["healthy"]),
    ("krank", ["sick", "ill"]),
    ("freundlich", ["friendly", "kind"]),
    ("nett", ["nice", "kind"]),
    ("höflich", ["polite"]),
    ("interessant", ["interesting"]),
    ("langweilig", ["boring", "dull"]),
    ("lustig", ["funny", "amusing"]),
    ("ernst", ["serious"]),
    ("ruhig", ["calm", "quiet"]),
    ("nervös", ["nervous", "anxious"]),
    ("mutig", ["brave", "courageous"]),
    ("dumm", ["stupid", "dumb"]),
    ("klug", ["smart", "clever"]),
    ("bekannt", ["known", "famous"]),
    ("fremd", ["foreign", "strange"]),
    ("frisch", ["fresh"]),
    ("trocken", ["dry"]),
    ("nass", ["wet"]),
    ("dunkel", ["dark"]),
    ("hell", ["bright", "light"]),

    # --- Places / geography ---
    ("Haus", ["house", "home"]),
    ("Wohnung", ["apartment", "flat"]),
    ("Zimmer", ["room"]),
    ("Küche", ["kitchen"]),
    ("Bad", ["bathroom"]),
    ("Schlafzimmer", ["bedroom"]),
    ("Schule", ["school"]),
    ("Universität", ["university"]),
    ("Arbeit", ["work"]),
    ("Stadt", ["city", "town"]),
    ("Land", ["country"]),
    ("Dorf", ["village"]),
    ("Straße", ["street", "road"]),
    ("Weg", ["way", "path"]),
    ("Auto", ["car"]),
    ("Zug", ["train"]),
    ("Bus", ["bus"]),
    ("Flugzeug", ["airplane"]),
    ("Schiff", ["ship"]),
    ("Fahrrad", ["bicycle"]),
    ("Geschäft", ["store", "shop", "business"]),
    ("Markt", ["market"]),
    ("Restaurant", ["restaurant"]),
    ("Krankenhaus", ["hospital"]),
    ("Kirche", ["church"]),
    ("Park", ["park"]),
    ("Garten", ["garden"]),
    ("Wald", ["forest", "woods"]),
    ("Berg", ["mountain"]),
    ("Fluss", ["river"]),
    ("See", ["lake"]),
    ("Meer", ["sea", "ocean"]),
    ("Insel", ["island"]),
    ("Welt", ["world"]),
    ("Himmel", ["sky", "heaven"]),
    ("Erde", ["earth", "ground"]),
    ("Sonne", ["sun"]),
    ("Mond", ["moon"]),
    ("Stern", ["star"]),
    ("Wetter", ["weather"]),
    ("Regen", ["rain"]),
    ("Schnee", ["snow"]),
    ("Wind", ["wind"]),
    ("Wolke", ["cloud"]),
    ("Flughafen", ["airport"]),
    ("Bahnhof", ["train station"]),
    ("Grenze", ["border"]),
    ("Brücke", ["bridge"]),

    # --- Everyday objects / abstract nouns ---
    ("Buch", ["book"]),
    ("Tisch", ["table"]),
    ("Stuhl", ["chair"]),
    ("Bett", ["bed"]),
    ("Fenster", ["window"]),
    ("Tür", ["door"]),
    ("Wand", ["wall"]),
    ("Boden", ["floor", "ground"]),
    ("Decke", ["ceiling", "blanket"]),
    ("Lampe", ["lamp"]),
    ("Uhr", ["clock", "watch"]),
    ("Telefon", ["telephone", "phone"]),
    ("Handy", ["cell phone", "mobile phone"]),
    ("Computer", ["computer"]),
    ("Fernseher", ["television", "TV"]),
    ("Tasche", ["bag"]),
    ("Geld", ["money", "cash"]),
    ("Preis", ["price", "cost"]),
    ("Beruf", ["profession", "job"]),
    ("Firma", ["company", "business"]),
    ("Chef", ["boss"]),
    ("Kollege", ["colleague", "coworker"]),
    ("Kunde", ["customer", "client"]),
    ("Problem", ["problem", "issue"]),
    ("Frage", ["question"]),
    ("Antwort", ["answer", "reply"]),
    ("Idee", ["idea", "concept"]),
    ("Grund", ["reason", "cause"]),
    ("Ziel", ["goal", "target"]),
    ("Plan", ["plan"]),
    ("Anfang", ["beginning", "start"]),
    ("Ende", ["end", "finish"]),
    ("Mitte", ["middle"]),
    ("Teil", ["part"]),
    ("Beispiel", ["example", "instance"]),
    ("Art", ["kind", "type"]),
    ("Sache", ["thing", "matter"]),
    ("Ding", ["thing"]),
    ("Person", ["person"]),
    ("Mensch", ["human", "person"]),
    ("Leute", ["people"]),
    ("Name", ["name"]),
    ("Wort", ["word"]),
    ("Satz", ["sentence"]),
    ("Sprache", ["language"]),
    ("Brief", ["letter"]),
    ("Nachricht", ["message", "news"]),
    ("Zeitung", ["newspaper", "paper"]),
    ("Geschichte", ["history", "story"]),
    ("Musik", ["music"]),
    ("Film", ["movie", "film"]),
    ("Bild", ["picture", "image"]),
    ("Licht", ["light"]),
    ("Feuer", ["fire"]),
    ("Luft", ["air"]),
    ("Krieg", ["war"]),
    ("Frieden", ["peace"]),
    ("Regierung", ["government"]),
    ("Gesetz", ["law", "rule"]),
    ("Recht", ["right", "law"]),
    ("Macht", ["power", "strength"]),
    ("Kraft", ["strength", "force"]),
    ("Angst", ["fear", "anxiety"]),
    ("Liebe", ["love"]),
    ("Hoffnung", ["hope"]),
    ("Glück", ["luck", "happiness"]),
    ("Sorge", ["worry", "concern"]),
    ("Schmerz", ["pain", "ache"]),
    ("Gefühl", ["feeling"]),
    ("Gedanke", ["thought"]),
    ("Erfahrung", ["experience"]),
    ("Erfolg", ["success", "achievement"]),
    ("Fehler", ["mistake", "error"]),
    ("Versuch", ["attempt", "try"]),
    ("Entscheidung", ["decision"]),
    ("Möglichkeit", ["possibility", "option"]),
    ("Wahrheit", ["truth"]),
    ("Lüge", ["lie"]),
    ("Geheimnis", ["secret"]),
    ("Regel", ["rule", "regulation"]),
    ("System", ["system"]),
    ("Programm", ["program"]),
    ("Projekt", ["project"]),
    ("Bericht", ["report"]),
    ("Information", ["information"]),
    ("Beispielweise", ["for example"]),
    ("Kunst", ["art"]),
    ("Wissenschaft", ["science"]),
    ("Technik", ["technology", "technique"]),
    ("Gesellschaft", ["society"]),
    ("Kultur", ["culture"]),
    ("Religion", ["religion"]),
    ("Politik", ["politics"]),
    ("Wirtschaft", ["economy"]),
    ("Gesundheit", ["health"]),
    ("Sicherheit", ["safety", "security"]),
    ("Freiheit", ["freedom"]),
    ("Zukunft", ["future"]),
    ("Vergangenheit", ["past"]),
    ("Gegenwart", ["present"]),
    ("Kraftwerk", ["power plant"]),
    ("Umwelt", ["environment"]),
    ("Natur", ["nature"]),
    ("Tier", ["animal"]),
    ("Hund", ["dog"]),
    ("Katze", ["cat"]),
    ("Vogel", ["bird"]),
    ("Pferd", ["horse"]),
    ("Baum", ["tree"]),
    ("Blume", ["flower"]),
    ("Gras", ["grass"]),
    ("Blatt", ["leaf"]),
    ("Kleidung", ["clothing", "clothes"]),
    ("Schuh", ["shoe"]),
    ("Hemd", ["shirt"]),
    ("Hose", ["pants", "trousers"]),
    ("Jacke", ["jacket"]),
    ("Hut", ["hat"]),
    ("Ring", ["ring"]),
    ("Schlüssel", ["key"]),
    ("Karte", ["card", "map"]),
    ("Papier", ["paper"]),
    ("Stift", ["pen", "pencil"]),
    ("Tasse", ["cup"]),
    ("Glas", ["glass"]),
    ("Teller", ["plate"]),
    ("Messer", ["knife"]),
    ("Gabel", ["fork"]),
    ("Löffel", ["spoon"]),
]


def strip_accents(text: str) -> str:
    """Fold German special characters to their ASCII equivalents."""
    replacements = {
        "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
        "Ä": "ae", "Ö": "oe", "Ü": "ue",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def normalize(text: str) -> str:
    text = text.strip().lower()
    text = strip_accents(text)
    text = "".join(ch for ch in text if ch.isalnum() or ch.isspace())
    text = " ".join(text.split())
    if text.startswith("to "):
        text = text[3:]
    return text


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            curr[j] = min(
                prev[j] + 1,       # deletion
                curr[j - 1] + 1,   # insertion
                prev[j - 1] + cost,  # substitution
            )
        prev = curr
    return prev[-1]


def is_close_enough(guess: str, answer: str) -> bool:
    """Allow small typos, scaled to the length of the answer."""
    if guess == answer:
        return True
    tolerance = 1 if len(answer) <= 5 else 2
    return levenshtein(guess, answer) <= tolerance


def check_answer(user_answer: str, accepted: list) -> bool:
    normalized_guess = normalize(user_answer)
    if not normalized_guess:
        return False
    for correct in accepted:
        normalized_correct = normalize(correct)
        if is_close_enough(normalized_guess, normalized_correct):
            return True
    return False


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"users": {}}


def save_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_user(data: dict) -> tuple:
    """Ask for a name and return (user_key, user_record), creating one if new."""
    display_name = input("What's your name? ").strip() or "Player"
    key = display_name.lower()
    if key not in data["users"]:
        data["users"][key] = {
            "display_name": display_name,
            "remaining": list(range(len(WORDS))),
            "history": [],
        }
        print(f"Welcome, {display_name}! Starting a new word pool for you.")
    else:
        print(f"Welcome back, {data['users'][key]['display_name']}!")
    return key, data["users"][key]


def render_line_graph(history: list, height: int = 12) -> str:
    """Render a simple ASCII line graph of per-session accuracy percentages."""
    if not history:
        return "(no previous sessions yet)"

    percents = [h["percent"] for h in history]
    min_v, max_v = min(percents), max(percents)
    if min_v == max_v:
        min_v, max_v = max(0, min_v - 10), min(100, max_v + 10)
        if min_v == max_v:
            min_v, max_v = 0, 100

    cols = len(percents)
    rows = height
    grid = [[" " for _ in range(cols)] for _ in range(rows)]

    def row_for(value):
        ratio = (value - min_v) / (max_v - min_v)
        return rows - 1 - round(ratio * (rows - 1))

    prev_row = None
    for col, value in enumerate(percents):
        row = row_for(value)
        if prev_row is not None:
            lo, hi = sorted((prev_row, row))
            for r in range(lo, hi + 1):
                if grid[r][col] == " ":
                    grid[r][col] = "|"
        grid[row][col] = "*"
        prev_row = row

    lines = []
    for r in range(rows):
        value_at_row = max_v - (r / (rows - 1)) * (max_v - min_v) if rows > 1 else max_v
        label = f"{value_at_row:5.0f}%"
        lines.append(f"{label} | " + "".join(grid[r]))
    lines.append(" " * 8 + "-" * cols)

    if cols <= 40:
        tick_line = " " * 8
        for i in range(cols):
            tick_line += str((i + 1) % 10)
        lines.append(tick_line)
        lines.append(" " * 8 + "(session number)")

    return "\n".join(lines)


def show_confetti(frames: int = 10, width: int = 50, height: int = 6) -> None:
    os.system("")  # enables ANSI escape processing on Windows consoles
    for _ in range(frames):
        for _ in range(height):
            line = "".join(
                f"{random.choice(CONFETTI_COLORS)}{random.choice(CONFETTI_CHARS)}{CONFETTI_RESET}"
                if random.random() < 0.1 else " "
                for _ in range(width)
            )
            print(line)
        time.sleep(0.15)


def show_well_done() -> None:
    show_confetti()
    color = random.choice(CONFETTI_COLORS)
    print(f"\n{color}{'=' * 50}")
    print("  🎉  W E L L   D O N E !  🎉")
    print("  You've learned every single word in the list!")
    print(f"{'=' * 50}{CONFETTI_RESET}\n")
    show_confetti()


def run_round(user: dict) -> None:
    remaining = user["remaining"]
    if not remaining:
        print("\nYou've mastered every word in the list! Resetting your pool so you can practice again.\n")
        remaining = list(range(len(WORDS)))
        user["remaining"] = remaining

    sample_size = min(ROUND_SIZE, len(remaining))
    chosen = random.sample(remaining, sample_size)

    score = 0
    print(f"\nGerman Vocabulary Quiz — {sample_size} words\n" + "-" * 40)

    for i, idx in enumerate(chosen, 1):
        german, translations = WORDS[idx]
        answer = input(f"[{i}/{sample_size}] What does '{german}' mean in English? ")
        correct = check_answer(answer, translations)
        if correct:
            score += 1
            print(f"  Correct! ({', '.join(translations)})\n")
            if idx in user["remaining"]:
                user["remaining"].remove(idx)
        else:
            print(f"  Not quite. Correct answer: {', '.join(translations)}\n")

    percent = score / sample_size * 100
    print("-" * 40)
    print(f"Session score: {score}/{sample_size} ({percent:.0f}%)")
    print(f"Total words learned: {len(WORDS) - len(user['remaining'])}/{len(WORDS)}")

    user["history"].append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "score": score,
        "total": sample_size,
        "percent": round(percent, 1),
    })

    if not user["remaining"]:
        show_well_done()
        user["remaining"] = list(range(len(WORDS)))


if __name__ == "__main__":
    print(f"Loaded {len(WORDS)} German words.")
    data = load_data()
    user_key, user = get_user(data)

    run_round(user)
    save_data(data)

    print("\nYour accuracy over time:\n")
    print(render_line_graph(user["history"]))
