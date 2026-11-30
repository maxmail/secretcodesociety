# Builds agents/agent01_handler.json ... agent03_quill.json ("Agent Files": host large on top, flashbacks below).
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOX = [160, 150, 760, 880]                 # big host window, top half
LOW = {"fit": "contain", "contain_width": 0.84, "contain_y": 0.775, "contain_max_h": 0.38}   # flashback panel, bottom
DOSSIER = "A classified agent dossier on a dark wooden desk: manila folder stamped TOP SECRET, a magnifying glass, a decoder wheel, warm lamplight. Wide 16:9, no readable names."
DECODER = "Copy branding/decoder_generic.png here."
BOARD = "Detective case board with photos, notes and red string, warm light. Wide 16:9."

def code(word, key):
    return " · ".join(str((ord(c) - 65 + key - 1) % 26 + 1) for c in word)

def agent(n, slug, host, host_image, voice, prompt, word, key, key_word, lines, story, note, fact, dial, outro_say, outro):
    sc = [{"photo": "s01_dossier", "photo_label": "Keeper dossier", "photo_note": DOSSIER, "lead": 1.9, "hold": 0.5,
           "say": lines[0], "show": lines[1], **LOW, "zoom": [1.06, 1.0],
           "overlays": [{"type": "title", "at": -1.9}, {"type": "stamp", "text": "TOP SECRET", "at": -0.9, "sfx": "thud"}]}]
    for photo, label, pnote, lab, say, show in story:
        sc.append({"photo": photo, "photo_label": label, "photo_note": pnote, "label": lab, "say": say, "show": show,
                   **LOW, "zoom": [1.0, 1.06]})
    photo, label, pnote, lab, say, show, nlines, sign = note
    sc.append({"photo": photo, "photo_label": label, "photo_note": pnote, "label": lab, "say": say, "show": show, "hold": 3.4,
               **LOW, "zoom": [1.0, 1.05],
               "overlays": [{"type": "note", "after_say": True, "at": 0.1, "lines": nlines, "sign": sign, "sfx": "type"}]})
    photo, label, pnote, lab, say, show, big, sub, at_word = fact
    assert at_word in say, at_word
    sc.append({"photo": photo, "photo_label": label, "photo_note": pnote, "label": lab, "say": say, "show": show, "hold": 1.6,
               **LOW, "zoom": [1.0, 1.06],
               "overlays": [{"type": "bignum", "text": big, "sub": sub, "at_word": at_word, "sfx": "thud"}]})
    assert "decode" in dial[0]
    sc.append({"photo": "s07_decoder", "photo_label": "Decoder", "photo_note": DECODER, "label": "KEEPER CODE",
               "say": dial[0], "show": dial[1], "hold": 4.6, "fit": "contain", "contain_width": 0.6, "contain_y": 0.78,
               "overlays": [{"type": "codecard", "title": "KEEPER CODE", "code": code(word, key), "dial": "SET DIAL:  A = ?",
                             "at_word": "decode", "sfx": "whoosh"},
                            {"type": "pause", "text": "PAUSE TO DECODE", "after_say": True, "at": 0.3}]})
    sc.append({"photo": "s08_case_board", "photo_label": "Case board", "photo_note": BOARD, "say": outro_say[0], "show": outro_say[1],
               "hold": 3.0, "fade_out": 0.7, **LOW, "zoom": [1.0, 1.04], "overlays": [{"type": "outro", "at": 0.0, **outro}]})
    out = {"case": f"{n:02d}", "file_label": "KEEPER FILE", "title": host.upper(), "presented_by": "", "host_name": host.upper(),
           "host_image": host_image, "output": f"agents/KeeperFile{n:02d}_{slug}.mp4", "photos_dir": f"agents/photos/{slug.lower()}",
           "voice": "en_US-ryan-high", "length_scale": 1.05, "elevenlabs_voice_id": voice, "avatar_model": "kling",
           "avatar_prompt": prompt, "avatar_box": BOX, "avatar_under_overlays": True, "caption_top": 1066, "title_y": 1440 if " " in host else 1500, "stamp_y": 1790 if " " in host else 1690, "decodes_to": word, "dial_key": key, "scenes": sc}
    p = os.path.join(ROOT, "agents", f"agent{n:02d}_{slug.lower()}.json")
    json.dump(out, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(os.path.basename(p), word, "A =", key, code(word, key))

agent(1, "Handler", "Handler", "handler", "JBFqnCBsd6RMkjVDRZzb",
      "A warm, wise spy chief in a trench coat speaking to camera, gentle smile, subtle natural head movement.",
      "REMEMBER", 10, "ten",
      ("Code Keepers, Handler here. Today's file is about me. It's time you knew why the Secret Code Society exists.",
       "Code Keepers, Handler here. Today's file is about *me*. It's time you knew *why* the Society exists."),
      [("s02_attic_box", "Attic box", "A dusty wooden box of old letters tied with string in a sunlit attic, 1970s. Wide 16:9.", "GRANDMOTHER'S ATTIC",
        "When I was a boy, I found a dusty box in my grandmother's attic. Inside were old letters, written in a code nobody could read.",
        "When I was a boy, I found a dusty box in my grandmother's attic. Inside were old letters, written in *code*."),
       ("s03_boy_desk", "Boy cracking code", "A boy of about ten at a desk at night with a lamp, pencil and old letters, working out a code. Wide 16:9.", "ONE SUMMER",
        "It took me a whole summer, one letter at a time. But I cracked it.",
        "It took me a *whole summer*, one letter at a time. But I *cracked it*."),
       ("s04_family_photo", "Old family photo", "An old sepia family photograph from the early 1900s lying on handwritten letters. Wide 16:9.", "A LOST STORY",
        "Inside was a family story no one had heard in a hundred years. A story nobody remembers is a story that's lost.",
        "Inside was a family story no one had heard in *100 years*. A story nobody remembers is a story that's *lost*.")],
      ("s05_dark_room", "Dark archive", "A dim archive room with empty shelves and a single lamp. Wide 16:9.", "THE ERASER",
       "But someone wants the world to forget. We call him the Eraser. Years ago, he left me this.",
       "But someone wants the world to *forget*. We call him *the Eraser*. Years ago, he left me this...",
       ["THE WORLD", "WILL", "FORGET."], "— THE ERASER"),
      ("s06_first_code", "First cracked code", "A child's notebook page with a code worked out in pencil, letters and numbers. Wide 16:9.", "KEEPER FACT",
       "Here's your number. I was ten years old when I cracked my first code.",
       "I was *10 years old* when I cracked my first code.", "10", "MY AGE", "ten years old"),
      ("Set your dial so A lines up with ten. Then, decode the word I live by.",
       "Set your dial so *A* lines up with *10*. Then decode the word I live by."),
      ("Solve it, and you'll have the first word of the Code Keeper's Oath. Two Keepers still have files for you. Handler out.",
       "Solve it, and you'll have the *first word* of the Code Keeper's Oath. Handler out."),
      {"head": "KEEPER FILE 01", "body": "Collect all three words", "next": "NEXT: KEEPER WREN"})

agent(2, "Wren", "Keeper Wren", "keeper_wren", "XrExE9yKIg1WjnnlVkGX",
      "A friendly young zookeeper with red hair speaking warmly to camera, natural head movement.",
      "LOOK", 8, "eight",
      ("Code Keepers, it's Keeper Wren. Handler says it's my turn to open my Keeper File.",
       "Code Keepers, it's *Keeper Wren*. Handler says it's my turn to open my *Keeper File*."),
      [("s02_creek_sketch", "Creek sketchbook", "A girl's open sketchbook with pencil drawings of frogs and birds on a rock beside a sunny creek. Wide 16:9.", "THE CREEK",
        "When I was a girl, I sketched every animal I met by the creek behind my house.",
        "When I was a girl, I *sketched* every animal I met by the creek behind my house."),
       ("s03_frogs", "Green frogs", "Little green frogs sitting on lily pads in a clear creek. Wide 16:9.", "MY FAVORITES",
        "My favorites were the little green frogs. Every spring, I drew them again.",
        "My favorites were the little *green frogs*. Every spring, I drew them again."),
       ("s04_dry_creek", "Dry creek", "A dried-up creek bed with cracked mud and an empty notebook page. Wide 16:9.", "ONE SUMMER",
        "Then one summer, the creek dried up, and the frogs were gone. That's why I became a zookeeper. When people really see animals, they want to protect them.",
        "Then the creek *dried up*, and the frogs were gone. That's why I became a *zookeeper*.")],
      ("s05_notebooks", "Notebooks", "A stack of worn field notebooks with animal sketches on a zookeeper's desk. Wide 16:9.", "THE ERASER",
       "But the Eraser wants people to forget about animals, too. He left a note in my notebook.",
       "But *the Eraser* wants people to forget about animals, too. He left a note...",
       ["OUT OF SIGHT,", "OUT OF", "MIND."], "— THE ERASER"),
      ("s06_first_notebook", "First notebook", "A child's first nature notebook with a frog drawing and a pencil. Wide 16:9.", "KEEPER FACT",
       "Here's your number. I was eight years old when I filled my first notebook.",
       "I was *8 years old* when I filled my first notebook.", "8", "MY AGE", "eight years old"),
      ("Set your dial so A lines up with eight. Then, decode the word that starts every discovery.",
       "Set your dial so *A* lines up with *8*. Then decode the word that starts every discovery."),
      ("Solve it, and keep your eyes open, Code Keeper. Keeper Wren out.",
       "Solve it, and keep your *eyes open*, Code Keeper. Keeper Wren out."),
      {"head": "KEEPER FILE 02", "body": "Collect all three words", "next": "NEXT: LIBRARIAN QUILL"})

agent(3, "Quill", "Librarian Quill", "library/Librarian Quill 9x16", "sZOxraCzmhuqOElChOKx",
      "A kind, grandmotherly librarian with an owl on her shoulder speaking warmly to camera, gentle head movement, the owl blinks and stays still.",
      "THINK", 3, "three",
      ("Code Keepers, I'm Librarian Quill, and this is Hoot. Here's my Keeper File.",
       "Code Keepers, I'm *Librarian Quill*, and this is *Hoot*. Here's my Keeper File."),
      [("s02_jumbled_letters", "Jumbled letters", "A young girl at a school desk looking at a page where the letters look jumbled, soft classroom light. Wide 16:9.", "WHEN I WAS LITTLE",
        "When I was a little girl, reading was hard for me. The letters jumbled, and I felt left behind.",
        "When I was little, *reading was hard* for me. The letters jumbled, and I felt left behind."),
       ("s03_code_book", "Code book gift", "A kind librarian's hands giving a small leather book of codes to a child in a cozy library. Wide 16:9.", "A GIFT",
        "Then a kind librarian handed me a book of codes. She said, reading is just cracking a code. You can do this.",
        "A kind librarian handed me a book of codes. She said, *reading is just cracking a code*. You can do this."),
       ("s04_reading_corner", "Reading corner", "A girl happily reading in a library window seat surrounded by books. Wide 16:9.", "COVER TO COVER",
        "I read that book three times, cover to cover. And I've loved reading ever since.",
        "I read it *three times*, cover to cover. And I've *loved reading* ever since.")],
      ("s05_stormy_window", "Stormy window", "A barn owl at a rain-streaked library window at night, lamplight inside. Wide 16:9.", "A STORMY NIGHT",
       "Years later, on a stormy night, an owl tapped at my library window. He had a note tied to his leg.",
       "Years later, on a *stormy night*, an owl tapped at my window. He had a *note* tied to his leg...",
       ["KEEP", "THE BOOKS", "SAFE."], "— A FRIEND"),
      ("s06_three_reads", "Well-read book", "A small, well-worn leather code book with three bookmarks in it. Wide 16:9.", "KEEPER FACT",
       "Here's your number. I read that code book three times.",
       "I read that code book *3 times*.", "3", "TIMES READ", "three times"),
      ("Set your dial so A lines up with three. Then, decode what every good reader does.",
       "Set your dial so *A* lines up with *3*. Then decode what every good reader does."),
      ("Now put all three words together, and say the Code Keeper's Oath with me. I will look closely, think carefully, and never let the world forget. Librarian Quill out.",
       "Say the oath with me: *I will look closely, think carefully, and never let the world forget.*"),
      {"head": "THE OATH", "body": "Look. Think. Remember.", "next": "WELCOME, CODE KEEPER"})
