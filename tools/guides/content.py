"""Content for the Secret Code Society educator guides."""


def enc(word, k):
    return [(ord(c) - 65 + k - 1) % 26 + 1 for c in word]


MUSEUM = {
    "slug": "museum",
    "mission_no": 1,
    "mission": "The Missing Ledger",
    "series": "The Museum Files",
    "host": "Handler",
    "file_label": "Case File",
    "accent": "#b3261e",
    "passphrase": "HISTORY",
    "passphrase_rule": "Write the first letter of every decoded word, in order.",
    "story": (
        "A guest ledger from 1929 has vanished from a history museum, and a villain called "
        "The Eraser is wiping history away one page at a time. In seven short episodes, Handler "
        "leads students through the galleries. Each episode teaches one true piece of history and "
        "ends with a coded clue. The answer to each clue points to the next gallery."
    ),
    "goals": [
        "Use a substitution cipher: match numbers to letters with a shifting key.",
        "Practice number sense: place value, “last two digits”, adding digits, and counting "
        "around a circle that wraps from 26 back to 1.",
        "Read and listen for evidence: the key number is hidden in a true fact.",
        "Connect objects to stories: what a stein, a poster, a statue or a music box tells us "
        "about the people who used it.",
        "Recognize that writing and codes shape history, from a wartime telegram to the "
        "Cherokee syllabary.",
    ],
    "episodes": [
        {
            "title": "The Missing Ledger",
            "about": "J.M. Davis put 99 guns on display in the lobby of his Mason Hotel in 1929, "
                     "and visitors signed a guest ledger. Now the ledger is gone.",
            "number": "J.M. Davis got his first gun at age 7.",
            "key": 7, "word": "HOTEL",
            "qs": ["Why might a hotel guest ledger be valuable to historians?",
                   "What could you learn about a town from the names in a guest book?"],
        },
        {
            "title": "The Coffee Shop Clue",
            "about": "Mr. Davis displayed beer steins in the old Mason Hotel coffee shop. "
                     "Most came from Germany, with hinged lids and pictures molded into them.",
            "number": "He collected about 1,200 steins. Drop the zeros: 12.",
            "key": 12, "word": "INN",
            "qs": ["Steins have pictures molded into them. What story would you put on yours?",
                   "Why do people collect things? What do you collect?"],
        },
        {
            "title": "The Wartime Code",
            "about": "World War I posters asked Americans to help. A secret German telegram, "
                     "cracked by British codebreakers, helped bring the U.S. into the war.",
            "number": "America joined the war in 1917. Use the last two digits: 17.",
            "key": 17, "word": "SPY",
            "qs": ["How did posters work like the internet or TV ads of their time?",
                   "Why does it matter who can read a secret message?"],
        },
        {
            "title": "Stories in Plaster",
            "about": "Rogers Groups were small plaster statues by sculptor John Rogers in the "
                     "1800s. Each showed a scene from everyday life, and families displayed "
                     "them in their parlors.",
            "number": "Mr. Davis came to Claremore in 1916. Last two digits: 16.",
            "key": 16, "word": "TALE",
            "qs": ["Pick a statue. What do you think happened just before and just after the scene?",
                   "What do we put in our homes today that tells a story?"],
        },
        {
            "title": "The Secret Song",
            "about": "Before radios, families played music boxes. Pins on a spinning cylinder pluck "
                     "metal teeth, so the pins are a code for the song.",
            "number": "These music boxes come from the 19th century: 19.",
            "key": 19, "word": "OCTAVE",
            "qs": ["How is a music box cylinder like a computer program?",
                   "If you changed one pin, what would happen to the song?"],
        },
        {
            "title": "The Written Code",
            "about": "In the 1820s, Sequoyah created a way to write the Cherokee language. Each "
                     "symbol stands for a sound, and soon thousands of Cherokee people could read "
                     "and write. The syllabary is still used today.",
            "number": "The syllabary has 85 characters. Add the digits: 8 + 5 = 13.",
            "key": 13, "word": "READ",
            "qs": ["How is a syllabary different from our alphabet?",
                   "Why is being able to write your own language important to a people?"],
        },
        {
            "title": "Case Closed",
            "about": "In the outlaw and lawman gallery, the missing ledger turns up, safe on an "
                     "archive shelf. Lawmen solved cases with records and careful notes.",
            "number": "The museum opened in 1969. Add 6 + 9 = 15.",
            "key": 15, "word": "YOU",
            "qs": ["How are careful notes like evidence?",
                   "Who keeps records today, and why do they matter?"],
        },
    ],
    "sensitivity": [
        ("Historic firearms",
         "The museum is known for its historic firearms collection. The episodes focus on history "
         "and collecting, not on how weapons are used. Before the visit, review the simple safety "
         "rule: if you ever see a real gun outside a museum case, don't touch it, leave the area, "
         "and tell an adult."),
        ("Cherokee history",
         "Episode 6 is about Sequoyah and the Cherokee syllabary. Present it as a living writing "
         "system that Cherokee people use today, not as a secret code. The Cherokee Nation "
         "Language Department shares syllabary charts and lessons at language.cherokee.org."),
    ],
}

ZOO = {
    "slug": "zoo",
    "mission_no": 2,
    "mission": "The Missing Field Guide",
    "series": "The Zoo Files",
    "presented_by": "Zoos4You",
    "host": "Keeper Wren",
    "file_label": "Zoo File",
    "accent": "#2f6b3a",
    "passphrase": "SAVE ANIMALS",
    "passphrase_rule": "Write the first letter of every decoded word, in order. "
                       "Then put the final word in front.",
    "story": (
        "The keepers' field guide, every page they ever wrote about the animals, has disappeared, "
        "and The Eraser is wiping animal facts away. Keeper Wren leads students through the zoo "
        "in seven short episodes. Each one shares true facts about one animal and ends with a "
        "coded clue. The key number is an animal fact."
    ),
    "goals": [
        "Use a substitution cipher: match numbers to letters with a shifting key.",
        "Practice number sense: counting body parts, months, degrees and years, and adding digits.",
        "Listen for evidence: the key number is hidden in a true animal fact.",
        "Describe adaptations: how bodies and behaviors help animals survive.",
        "Connect learning to conservation: the final mission is SAVE ANIMALS.",
    ],
    "episodes": [
        {
            "title": "The Missing Field Guide",
            "about": "Keepers wrote everything they learned in one field guide, and now it's gone. "
                     "The first clue is with the giraffes, the tallest animals on Earth.",
            "number": "A giraffe's long neck has just 7 bones, the same as yours.",
            "key": 7, "word": "AQUARIUM",
            "qs": ["Giraffes and people have the same number of neck bones. How can a giraffe's "
                   "neck be so long?",
                   "Why would keepers write down what they learn about animals?"],
        },
        {
            "title": "Eight Arms",
            "about": "The octopus can open jars, squeeze through tiny gaps, change color to hide, "
                     "and taste with the suckers on its eight arms.",
            "number": "An octopus has 3 hearts.",
            "key": 3, "word": "NOSE",
            "qs": ["Which octopus skill would you most like to have, and why?",
                   "How does changing color help an animal survive?"],
        },
        {
            "title": "The Giant's Nose",
            "about": "Elephants are the largest land animals. A trunk is a nose and upper lip "
                     "joined together, and elephant families are led by the oldest female, the "
                     "matriarch.",
            "number": "A baby elephant grows inside its mother for about 22 months.",
            "key": 22, "word": "INSECTS",
            "qs": ["List all the jobs an elephant's trunk can do.",
                   "Why might the oldest female make a good leader for the herd?"],
        },
        {
            "title": "The Waggle Dance",
            "about": "Honeybees live in a hive of thousands of sisters, build six-sided wax cells, "
                     "and use the waggle dance to tell other bees where flowers are.",
            "number": "A honeybee has 5 eyes: two big ones and three tiny ones on top.",
            "key": 5, "word": "MOTH",
            "qs": ["The waggle dance is a code. What other codes do animals use?",
                   "Why are six-sided cells a smart shape for honeycomb?"],
        },
        {
            "title": "Slow and Steady",
            "about": "Sloths live high in rainforest trees and move very slowly. They eat, sleep "
                     "and have babies hanging upside down, and their fur is home to algae and "
                     "tiny moths.",
            "number": "A two-toed sloth has 2 long claws on each front foot.",
            "key": 2, "word": "AWAKE",
            "qs": ["How could moving slowly help a sloth stay safe?",
                   "Why would green fur be useful in a rainforest?"],
        },
        {
            "title": "Eyes in the Dark",
            "about": "Owls hunt at night. Their round faces guide sound to their ears, and soft-edged "
                     "feathers let them fly almost silently.",
            "number": "An owl can turn its head 270 degrees. Add the digits: 2 + 7 + 0 = 9.",
            "key": 9, "word": "LIFE",
            "qs": ["Why would a silent flier be a better hunter?",
                   "Try turning your head. How far can you go compared with an owl?"],
        },
        {
            "title": "Case Closed",
            "about": "Giant tortoises can live more than 100 years, and a tortoise's shell is part "
                     "of its skeleton. The missing field guide turns up in the tortoise yard.",
            "number": "100 years. Add the digits: 1 + 0 + 0 = 1.",
            "key": 1, "word": "SAVE",
            "qs": ["What would a 100-year-old tortoise have seen in its lifetime?",
                   "What can kids do to help save animals?"],
        },
    ],
    "sensitivity": [
        ("A generic zoo",
         "Zoos4You is a stand-in zoo, so the mission works with any zoo, aquarium or "
         "nature center. Students can look for the same animals, or similar ones, at your local zoo."),
        ("Animal facts",
         "Facts are written for grades 3–8 and kept simple. Some numbers are averages, such as "
         "an elephant's pregnancy of about 22 months, which is a good chance to talk about "
         "“about” and “average”."),
    ],
}

for m in (MUSEUM, ZOO):
    for e in m["episodes"]:
        e["code"] = enc(e["word"], e["key"])
