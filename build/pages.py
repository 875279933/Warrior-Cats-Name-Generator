# -*- coding: utf-8 -*-
"""Page definitions. Run this file to rebuild every generator page."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pagekit import build, write, TOOLS

HOME = ("/", "Home")
HUB = ("/name/", "Name generators")

RULES_BLOCK = """
<h2>The rules this generator follows</h2>
<p>Most name generators online glue two random words together. That produces names
like <em>Sparklefeather</em> or <em>Moonstar</em>, which break the conventions the
books and most roleplay groups use. This one enforces the conventions instead:</p>
<ul class="rule-list">
<li>Kits always end in <strong>-kit</strong> until they are six moons old.</li>
<li>Apprentices always end in <strong>-paw</strong> until their warrior ceremony.</li>
<li>Leaders always end in <strong>-star</strong>, given at the nine-life ceremony.</li>
<li>Medicine cats never receive a battle suffix such as <em>-claw</em>, <em>-fang</em> or <em>-strike</em>.</li>
<li>Prefixes are things a cat could actually meet: plants, weather, terrain, prey, pelt colours.
Never a hammer, a shoe or a clock.</li>
<li>Moon, Star and Spirit are never used as prefixes.</li>
<li>A prefix and a suffix are never both body parts, so you will not get <em>Tailheart</em>.</li>
<li>Names that match a character from the books are filtered out, so what you get is yours to use.</li>
</ul>
<p>Each result also shows the four life stages for that prefix, so you can write a cat
from kit to leader without the name changing halfway through your story.</p>
"""

LIFE_BLOCK = """
<h2>Reading a result</h2>
<p>Every card breaks the name into its two halves and tells you what each half means.
That matters when you are naming a character: a prefix describes what the cat looks
like or where they come from, and the suffix is what the clan decided to honour in them.
A name you can explain is a name that fits.</p>
<div class="callout"><strong>Example.</strong> A prefix meaning "a thorny thicket"
paired with a suffix meaning "a fighter's weapon" reads as a cat who is hard to
push around. Swap the suffix for one meaning "a soft green frond" and the same
prefix suddenly describes a cat who keeps peace in camp.</div>
<p>The four grey chips under each name are the same prefix carried through the cat's
life. Use them in order and your character's name stays consistent from the nursery
to the leader's den.</p>
"""


def page(slug, nav_current, depth, title, desc, h1, subtitle, intro, content,
         faqs, data_attrs, og_title=None, og_desc=None, og_alt="", og_image="/images/Bluestar.jpg",
         trail=None, skip_tool=None, schema_name=None, schema_desc=None):
    return dict(
        slug=slug, nav_current=nav_current, depth=depth,
        title=title, desc=desc, h1=h1, subtitle=subtitle,
        intro=intro, content=content, faqs=faqs, data_attrs=data_attrs,
        og_title=og_title or title, og_desc=og_desc or desc, og_alt=og_alt, og_image=og_image,
        url="https://warriorcatsnamegenerator.net" + slug,
        trail=trail or [HOME, (slug, h1)],
        skip_tool=skip_tool or slug,
        schema_name=schema_name or h1,
        schema_desc=schema_desc or desc,
    )


PAGES = []

# ---------------------------------------------------------------- home
PAGES.append(page(
    slug="/", nav_current="/", depth=0,
    title="Warrior Cats Name Generator - Canon-Safe Clan Cat Names",
    desc="Generate Warrior Cats names that follow the books' rules: kits get -kit, apprentices -paw, leaders -star. Pick clan, rank, coat and mood, see what each name means, and copy it.",
    h1="Warrior Cats Name Generator",
    subtitle="Pick a clan, a rank and a coat. Get names that follow the books' rules, with the meaning of every part.",
    intro="""
<p>Choose a clan, a rank, a coat colour and a mood, then press <strong>Generate names</strong>.
Every result is built from a prefix and a suffix the way the books build them, and each card
shows what both halves mean plus the same prefix carried from kit to leader.</p>
<p>Nothing here is a random word pairing. Kits get <em>-kit</em>, apprentices get <em>-paw</em>,
leaders get <em>-star</em>, and names that already belong to a character in the books are filtered out.</p>
""",
    content=RULES_BLOCK + LIFE_BLOCK + """
<h2>How to pick the right filters</h2>
<table class="tbl">
<tr><th>Filter</th><th>What it changes</th></tr>
<tr><td><strong>Rank</strong></td><td>Decides the suffix. Kit, apprentice and leader are fixed by the books; warrior, medicine cat, queen and elder draw from different pools.</td></tr>
<tr><td><strong>Clan</strong></td><td>Keeps prefixes that fit the territory. A RiverClan cat gets water, reed and fish words; a ShadowClan cat gets marsh, pine and dusk words.</td></tr>
<tr><td><strong>Gender</strong></td><td>Excludes prefixes the books lean one way on. The result still tells you which gender it assumed.</td></tr>
<tr><td><strong>Coat colour</strong></td><td>Pulls prefixes that describe that pelt, so a ginger cat gets fire, ember and fox words rather than frost or soot.</td></tr>
<tr><td><strong>Mood</strong></td><td>Bright and gentle, or dark and fierce. Useful for a villain or a Dark Forest cat.</td></tr>
<tr><td><strong>Fix the prefix</strong></td><td>Keeps one prefix across every name, so you can compare suffixes for a cat you already have in mind.</td></tr>
<tr><td><strong>Avoid a word</strong></td><td>Drops any name containing it, which helps when a word already belongs to another character in your story.</td></tr>
</table>
""",
    faqs=[
        ("Are these names safe to use for my own character?",
         "Yes. Names that match a character from the books are filtered out, and everything else is built fresh from the prefix and suffix pools. Use them in fanfiction, roleplay, art or a character sheet."),
        ("Why does my apprentice never come out as something like Bramblestride?",
         "Because apprentices only ever carry -paw in the books. The rank you pick decides the suffix, so an apprentice result always ends in -paw."),
        ("Can I keep one prefix and try different suffixes?",
         "Yes. Type a prefix into the Fix the prefix box and press Generate names. Every result keeps that prefix and shows a different suffix."),
        ("Why can I not get a name starting with Moon, Star or Spirit?",
         "Those words are not used as prefixes in the books or in most roleplay groups, so they are left out of the prefix pool. Moon still appears as a suffix for medicine cats and queens."),
        ("What do the four grey chips under each name mean?",
         "They are the same prefix at each stage of the cat's life: kit, apprentice, warrior and leader. Copy the one that matches where your cat is in the story."),
        ("Is the generator free?",
         "Yes. There is no signup, no email and no daily limit. Saved names stay in your own browser."),
    ],
    data_attrs=' data-rank="any" data-count="6"',
    og_image="/images/Firestar.jpg" if False else "/images/Bluestar.jpg",
    og_alt="A generated Warrior Cats name card showing the prefix, the suffix and what each part means",
    schema_name="Warrior Cats Name Generator",
    schema_desc="A free browser tool that generates Warrior Cats names following the books' naming rules, with the meaning of each prefix and suffix and the name's four life stages.",
))

# ---------------------------------------------------------------- hub
PAGES.append(page(
    slug="/name/", nav_current="/name/", depth=1,
    title="Warrior Cats Name Generators - Every Tool in One Place",
    desc="All the Warrior Cats name generators on one page: random names, leader, apprentice, kit, male, female, evil, short WCUE names, names with meanings, plus a name checker and the full prefix and suffix lists.",
    h1="Warrior Cats Name Generators",
    subtitle="Every tool on this site, each one built for a different kind of cat.",
    intro="""
<p>Each generator below is a working tool rather than an article. Pick the one that matches
the cat you are naming: a leader needs <em>-star</em>, an apprentice needs <em>-paw</em>,
a villain needs darker words, and a Roblox tag needs a short name.</p>
<p>All of them share the same rule set, so a name generated on one page would pass on any other.</p>
""",
    content=RULES_BLOCK + """
<h2>Which generator should you use?</h2>
<table class="tbl">
<tr><th>If you are naming</th><th>Use</th></tr>
<tr><td>A cat and you have no preference yet</td><td><a href="/name/random-warrior-cats-name-generator.html">Random name generator</a></td></tr>
<tr><td>A clan leader or a past leader</td><td><a href="/name/warrior-cats-leader-name-generator.html">Leader name generator</a></td></tr>
<tr><td>A cat in training</td><td><a href="/name/warrior-cats-apprentice-name-generator.html">Apprentice name generator</a></td></tr>
<tr><td>A newborn or a nursery kit</td><td><a href="/name/warrior-cats-kit-name-generator.html">Kit name generator</a></td></tr>
<tr><td>A tom</td><td><a href="/name/warrior-cat-name-generator-male.html">Male name generator</a></td></tr>
<tr><td>A she-cat</td><td><a href="/name/warrior-cats-name-generator-female.html">Female name generator</a></td></tr>
<tr><td>A villain, exile or Dark Forest cat</td><td><a href="/name/evil-warrior-cats-name-generator.html">Evil name generator</a></td></tr>
<tr><td>A Roblox Warrior Cats Ultimate Edition cat</td><td><a href="/name/wcue-warrior-cats-name-generator.html">WCUE short names</a></td></tr>
<tr><td>A cat and you want to know why the name works</td><td><a href="/name/warrior-cats-name-generator-with-meanings.html">Names with meanings</a></td></tr>
<tr><td>A name you already wrote</td><td><a href="/name/warrior-cats-name-checker.html">Name checker</a></td></tr>
<tr><td>A whole clan rather than one cat</td><td><a href="/clan/">Clan name generator</a></td></tr>
</table>
""",
    faqs=[
        ("Do all these generators use the same rules?",
         "Yes. They all run on the same prefix and suffix pools with the same restrictions, so a name from one page would be accepted on any other. The pages differ in which filters are locked."),
        ("Can I use these names in fanfiction or roleplay?",
         "Yes. Names matching characters from the books are filtered out, so what you get is an original combination you can use freely."),
        ("Is there a limit on how many names I can generate?",
         "No. Generate as many as you like, and save the ones you want to keep. Saved names stay in your own browser."),
    ],
    data_attrs=' data-rank="any" data-count="6"',
    og_image="/images/Cloudstar.jpg",
    og_alt="The full list of Warrior Cats name generators on one page",
    trail=[HOME, HUB],
    skip_tool="/name/",
    schema_name="Warrior Cats Name Generators",
    schema_desc="An index of free Warrior Cats name generators for leaders, apprentices, kits, toms, she-cats, villains and short Roblox names, plus a name checker and the full prefix and suffix lists.",
))

# ---------------------------------------------------------------- random
PAGES.append(page(
    slug="/name/random-warrior-cats-name-generator.html",
    nav_current="/name/", depth=1,
    title="Random Warrior Cats Name Generator - Any Rank, Any Clan",
    desc="A random Warrior Cats name generator that rolls any rank and any clan. Every name follows the books' suffix rules, comes with its meaning, and is filtered against characters from the books.",
    h1="Random Warrior Cats Name Generator",
    subtitle="Any rank, any clan, one click. Every name still obeys the suffix rules.",
    intro="""
<p>Leave the filters on their defaults and press <strong>Generate names</strong> for a mixed
batch: warriors, apprentices, kits, leaders, medicine cats, queens, elders, loners and
kittypets, across all five clans. Narrow it down whenever you want a specific kind of cat.</p>
<p>Random does not mean rule-free. A kit still ends in <em>-kit</em>, an apprentice still ends
in <em>-paw</em>, and a leader still ends in <em>-star</em>, whatever the dice roll.</p>
""",
    content=RULES_BLOCK + LIFE_BLOCK,
    faqs=[
        ("What does random actually mean here?",
         "The rank, clan, prefix and suffix are all drawn at random from the pools. The rules are applied afterwards, so a random result is still a valid name rather than two words stuck together."),
        ("Will I get names of characters from the books?",
         "No. Names that match a known character are filtered out and re-rolled, so every result is an original combination."),
        ("Can I generate a random name for a specific clan?",
         "Yes. Set the Clan filter to the clan you want and the prefix pool narrows to words that fit that territory."),
        ("How many names can I roll at once?",
         "Up to twenty in a single click. Use the How many filter to choose one, three, six, ten or twenty."),
    ],
    data_attrs=' data-rank="any" data-count="10"',
    og_image="/images/Crowfrost.jpg",
    og_alt="Randomly generated Warrior Cats names across several ranks and clans",
))

# ---------------------------------------------------------------- leader
PAGES.append(page(
    slug="/name/warrior-cats-leader-name-generator.html",
    nav_current="/name/warrior-cats-leader-name-generator.html", depth=1,
    title="Warrior Cats Leader Name Generator - Every Name Ends in -Star",
    desc="Generate Warrior Cats leader names that always end in -star, the way a nine-life ceremony names a leader. Pick the clan, coat and mood, and see each name's meaning and full life story.",
    h1="Warrior Cats Leader Name Generator",
    subtitle="Every result ends in -star, because that is how a leader is named.",
    intro="""
<p>A leader's name is the one they earned as a warrior plus <em>-star</em>, given by the
medicine cat at the nine-life ceremony. This page locks the rank, so every name you roll
already ends the right way.</p>
<p>Pick a clan to keep the prefix inside that territory, or leave it open to roll across all five.</p>
""",
    content="""
<h2>How leader names work in the books</h2>
<p>When a deputy becomes leader, they travel to the Moonstone, the Moonpool or a high rock,
and StarClan grants nine lives. The ceremony ends with the medicine cat naming them. The
warrior name stays, and <em>star</em> is added to the end of it.</p>
<p>That is why there is no such thing as a leader called Frostclawstar or
Bramblestarheart. Those suffixes belong to warriors. If a generator hands you one, it is
not following the books.</p>
<h3>What makes a good leader prefix</h3>
<ul class="rule-list">
<li>It should suit the clan's territory: forest and fire words for ThunderClan, water and
reed words for RiverClan, marsh and dusk words for ShadowClan, moor and wind words for
WindClan, canopy and cliff words for SkyClan.</li>
<li>It should be something a cat could know. No tools, no machines, no human objects.</li>
<li>It stays the same for the cat's whole life, so choose one you will still like in a
story set ten seasons later.</li>
</ul>
<h3>Using the life stages</h3>
<p>Each card shows the same prefix as a kit, an apprentice, a warrior and a leader. If you
are writing a leader's backstory, copy the earlier stages too so the name is consistent
across your chapters.</p>
""" + LIFE_BLOCK,
    faqs=[
        ("Do all leaders have to end in -star?",
         "Yes. In the books every clan leader receives -star at the nine-life ceremony, and this generator only produces names that end that way."),
        ("Can I pick which clan the leader belongs to?",
         "Yes. Set the Clan filter to ThunderClan, RiverClan, ShadowClan, WindClan or SkyClan and the prefixes narrow to words that fit that territory."),
        ("Can I use these leader names for my own clan?",
         "Yes. Names that match leaders from the books are filtered out, so each result is an original combination you can use freely."),
        ("Why do some leader names look short?",
         "A leader's name is their warrior prefix plus -star. Short prefixes are allowed as long as the result reads as a single name."),
    ],
    data_attrs=' data-rank="leader" data-lock-rank="true" data-count="6" data-hide="lockSuffix"',
    og_image="/images/Cedarstar.jpg",
    og_alt="Generated Warrior Cats leader names, each ending in -star",
))

# ---------------------------------------------------------------- apprentice
PAGES.append(page(
    slug="/name/warrior-cats-apprentice-name-generator.html",
    nav_current="/name/warrior-cats-apprentice-name-generator.html", depth=1,
    title="Warrior Cats Apprentice Name Generator - Only -Paw Names",
    desc="Generate Warrior Cats apprentice names that always end in -paw, the way the books name a cat in training. Pick clan, coat and mood, and see the warrior and leader name the same cat would carry later.",
    h1="Warrior Cats Apprentice Name Generator",
    subtitle="Only -paw names, plus the warrior and leader name the same cat would earn later.",
    intro="""
<p>An apprentice keeps the prefix they were given as a kit and swaps <em>-kit</em> for
<em>-paw</em>. That suffix stays until their warrior ceremony. This page locks the rank,
so every result ends in <em>-paw</em> and nothing else.</p>
<p>Each card also shows the warrior and leader name the same prefix would produce, so you
can plan a character's whole life before you start writing.</p>
""",
    content="""
<h2>Why apprentices only ever use -paw</h2>
<p>In the books a kit's <em>-kit</em> suffix becomes <em>-paw</em> when they are six moons
old and begin training. The prefix does not change. When the leader decides they are ready,
the <em>-paw</em> is replaced with a suffix that reflects the cat's pelt, skill or character.</p>
<p>That is why names like Bramblestride or Ferndash do not exist. A generator that
produces them is treating the suffix as decoration instead of a rank marker.</p>
<h3>What to look for in an apprentice name</h3>
<ul class="rule-list">
<li>A prefix you will still want after the warrior ceremony, because it never changes.</li>
<li>A prefix that suits the clan the apprentice is born into.</li>
<li>A prefix that leaves room for a good warrior suffix. Try the Fix the suffix box with
a few candidates and see which pair reads best.</li>
</ul>
""" + LIFE_BLOCK,
    faqs=[
        ("Why do all the names end in -paw?",
         "Because apprentices always carry -paw in the books, from six moons old until their warrior ceremony. The rank is locked on this page so no result breaks that rule."),
        ("Can I see what this cat would be called as a warrior?",
         "Yes. The grey chips under each name show the same prefix as a kit, an apprentice, a warrior and a leader."),
        ("Can I choose the clan?",
         "Yes. Set the Clan filter and the prefixes narrow to words that fit that clan's territory."),
        ("Can I use these names for my own characters?",
         "Yes. Names matching characters from the books are filtered out, so each result is an original combination."),
    ],
    data_attrs=' data-rank="apprentice" data-lock-rank="true" data-count="6" data-hide="lockSuffix"',
    og_image="/images/Briarpaw.jpg",
    og_alt="Generated Warrior Cats apprentice names, each ending in -paw",
))

# ---------------------------------------------------------------- kit
PAGES.append(page(
    slug="/name/warrior-cats-kit-name-generator.html",
    nav_current="/name/warrior-cats-kit-name-generator.html", depth=1,
    title="Warrior Cats Kit Name Generator - Only -Kit Names",
    desc="Generate Warrior Cats kit names that always end in -kit. Pick the clan and coat, and see the apprentice, warrior and leader name the same cat would carry later in life.",
    h1="Warrior Cats Kit Name Generator",
    subtitle="Only -kit names, plus the names the same cat would carry later.",
    intro="""
<p>A kit's name is a prefix plus <em>-kit</em>, and it is the name they keep until they
become an apprentice. This page locks the rank so every result ends in <em>-kit</em>.</p>
<p>Because the prefix never changes, the kit name you pick here decides the cat's name for
life. Each card shows the later stages so you can check the whole arc before you commit.</p>
""",
    content="""
<h2>Choosing a kit name that still works later</h2>
<p>The hardest part of naming a kit is that the prefix is permanent. A prefix that sounds
cute in the nursery can sound odd on a leader. Use the life stages under each result to
check the whole arc at once.</p>
<ul class="rule-list">
<li>Pick a prefix you would be happy to see in front of <em>-star</em> one day.</li>
<li>Keep it inside the clan's territory so the name reads as native.</li>
<li>Avoid prefixes that are also suffixes, because the joined name can read as a
different word.</li>
</ul>
<h3>Kits and the nursery</h3>
<p>Kits are named by their mother or by the leader, usually after something about their
pelt or the day they were born. A prefix drawn from weather or season works well for a
kit born in a hard winter, and the meaning on each card tells you what the prefix evokes.</p>
""" + LIFE_BLOCK,
    faqs=[
        ("Why do all the names end in -kit?",
         "Because kits always carry -kit in the books, from birth until they are six moons old. The rank is locked on this page so every result follows that rule."),
        ("Does the prefix change when the kit grows up?",
         "No. The prefix stays for life. Only the suffix changes: -kit becomes -paw, then a warrior suffix, then -star for a leader."),
        ("Can I see the later names for the same cat?",
         "Yes. The grey chips under each name show the apprentice, warrior and leader versions of the same prefix."),
        ("Can I use these kit names in my story?",
         "Yes. Names matching characters from the books are filtered out, so each result is an original combination."),
    ],
    data_attrs=' data-rank="kit" data-lock-rank="true" data-count="6" data-hide="lockSuffix"',
    og_image="/images/Dawnpelt.jpg",
    og_alt="Generated Warrior Cats kit names, each ending in -kit",
))

# ---------------------------------------------------------------- male
PAGES.append(page(
    slug="/name/warrior-cat-name-generator-male.html",
    nav_current="/name/warrior-cat-name-generator-male.html", depth=1,
    title="Warrior Cat Name Generator Male - Tom Names by Clan and Rank",
    desc="A Warrior Cats name generator for male cats. Rolls tom names only, with the rank, clan, coat and mood you choose, plus the meaning of each part and the cat's four life stages.",
    h1="Warrior Cat Name Generator for Male Cats",
    subtitle="Toms only, at any rank, in any clan.",
    intro="""
<p>This page locks the gender filter to tom, so every result is a male name. Rank, clan,
coat and mood stay open, which means you can roll a tom kit, a tom apprentice, a tom
warrior or a tom leader from the same page.</p>
<p>The books do not restrict prefixes by gender, so the pool is broad. What the filter does
is leave out prefixes the series leans the other way on, so the results read as tom names.</p>
""",
    content="""
<h2>Naming a tom</h2>
<p>The books name toms and she-cats from the same world, so there is no separate male
naming system. What differs is which prefixes the series tends to use. Prefixes drawn
from predators, weather and hard terrain show up more often on toms; prefixes drawn from
flowers and soft plants show up more often on she-cats.</p>
<p>That is a tendency, not a rule, and this generator treats it as one: it removes the
strongly leaning prefixes rather than forcing a narrow pool.</p>
<h3>Three things worth checking</h3>
<ul class="rule-list">
<li>The rank suffix. A tom apprentice still ends in <em>-paw</em>.</li>
<li>The clan. A tom from WindClan should not carry a river prefix unless there is a story
reason for it.</li>
<li>The coat. A black tom with a frost prefix is a mismatch unless you want the irony.</li>
</ul>
""" + RULES_BLOCK,
    faqs=[
        ("Are these names only for toms?",
         "Yes. The gender filter is locked to tom on this page. For she-cats use the female name generator."),
        ("Do toms use different suffixes from she-cats?",
         "No. Suffixes mark rank, not gender. A tom apprentice ends in -paw exactly like a she-cat apprentice."),
        ("Can I still pick the rank and clan?",
         "Yes. Only gender is locked. Rank, clan, coat colour, mood and length are all open."),
        ("Can I use these names for my own characters?",
         "Yes. Names matching characters from the books are filtered out, so each result is an original combination."),
    ],
    data_attrs=' data-rank="any" data-gender="tom" data-lock-gender="true" data-count="6" data-hide="gender"',
    og_image="/images/Ashfur.jpg",
    og_alt="Generated male Warrior Cats names across several ranks",
))

# ---------------------------------------------------------------- female
PAGES.append(page(
    slug="/name/warrior-cats-name-generator-female.html",
    nav_current="/name/warrior-cats-name-generator-female.html", depth=1,
    title="Warrior Cats Name Generator Female - She-Cat Names by Clan and Rank",
    desc="A Warrior Cats name generator for female cats. Rolls she-cat names only, with the rank, clan, coat and mood you choose, plus the meaning of each part and the cat's four life stages.",
    h1="Warrior Cats Name Generator for Female Cats",
    subtitle="She-cats only, at any rank, in any clan.",
    intro="""
<p>This page locks the gender filter to she-cat, so every result is a female name. Rank,
clan, coat and mood stay open, so you can roll a she-cat kit, apprentice, warrior,
medicine cat, queen or leader from one page.</p>
<p>Queens are included as a rank. In the books a queen is a she-cat with kits, and she
keeps her warrior name, so the suffix pool for queens leans softer.</p>
""",
    content="""
<h2>Naming a she-cat</h2>
<p>The books draw she-cat prefixes from the same natural world as toms, with a visible
lean towards flowers, soft plants and lighter colours. This generator leaves out the
prefixes the series strongly leans the other way on, so the results read as she-cat names
without shrinking the pool too far.</p>
<h3>Queens and medicine cats</h3>
<p>Two ranks change the suffix pool more than gender does. Queens tend to receive softer
suffixes such as <em>-flower</em>, <em>-petal</em> or <em>-nest</em>. Medicine cats avoid
battle suffixes entirely, so you will not see a medicine cat called anything ending in
<em>-claw</em> or <em>-fang</em>.</p>
<ul class="rule-list">
<li>Pick the rank first. It decides the suffix before anything else does.</li>
<li>Then pick the clan, so the prefix fits the territory.</li>
<li>Use the coat filter last, to match the pelt you have in mind.</li>
</ul>
""" + RULES_BLOCK,
    faqs=[
        ("Are these names only for she-cats?",
         "Yes. The gender filter is locked to she-cat on this page. For toms use the male name generator."),
        ("Can I generate queen names here?",
         "Yes. Set the Rank filter to Queen. Queens draw from a softer suffix pool, matching how the books name them."),
        ("Do she-cats use different suffixes from toms?",
         "No. Suffixes mark rank, not gender. The difference is in which prefixes are used."),
        ("Can I use these names for my own characters?",
         "Yes. Names matching characters from the books are filtered out, so each result is an original combination."),
    ],
    data_attrs=' data-rank="any" data-gender="shecat" data-lock-gender="true" data-count="6" data-hide="gender"',
    og_image="/images/Berryheart.jpg",
    og_alt="Generated female Warrior Cats names across several ranks",
))

# ---------------------------------------------------------------- evil
PAGES.append(page(
    slug="/name/evil-warrior-cats-name-generator.html",
    nav_current="/name/evil-warrior-cats-name-generator.html", depth=1,
    title="Evil Warrior Cats Name Generator - Dark Forest and Villain Names",
    desc="Generate dark Warrior Cats names for villains, exiles and Dark Forest cats. Uses darker prefixes and suffixes while keeping the rank rules, so an evil apprentice still ends in -paw.",
    h1="Evil Warrior Cats Name Generator",
    subtitle="Darker words for villains, rogues and Dark Forest cats, with the rank rules intact.",
    intro="""
<p>This page locks the mood filter to dark, so the prefix and suffix pools narrow to
harder words: ash, soot, night, scar, thorn, fang. The rank rules still apply, which means
an evil apprentice still ends in <em>-paw</em> and an evil leader still ends in
<em>-star</em>.</p>
<p>That distinction matters. A villain named <em>Nightclawstar</em> is not a dark name,
it is a broken one.</p>
""",
    content="""
<h2>What makes a name read as dark</h2>
<p>Dark names come from the same natural world as every other Clan name. The difference
is which parts of it they draw on: fire after it has burned out, the hours after sunset,
plants that defend themselves, and wounds rather than coats.</p>
<ul class="rule-list">
<li>Prefixes from burnt wood, night, marsh and thorny plants.</li>
<li>Suffixes from fighting, wounds and shadow rather than flowers and light.</li>
<li>The rank suffix still wins. A Dark Forest kit is still a kit.</li>
</ul>
<h3>Dark does not mean rule-free</h3>
<p>The books' naming rules apply to villains exactly as they apply to heroes. A Dark
Forest warrior still carries a warrior suffix, and a Dark Forest leader still received
<em>-star</em> at a ceremony. Breaking the rules does not make a name sinister, it makes
it wrong.</p>
<div class="callout"><strong>Note.</strong> Moon, Star and Spirit are never used as
prefixes here either. If you want a name that sounds ominous, reach for night, dusk or
shadow instead.</div>
""" + LIFE_BLOCK,
    faqs=[
        ("Do evil cats follow the same naming rules?",
         "Yes. Rank still decides the suffix, so an evil apprentice ends in -paw and an evil leader ends in -star. Only the prefix and suffix pools change."),
        ("Can I use these for Dark Forest cats?",
         "Yes. The dark pool suits Dark Forest cats, exiles, rogues and villains. Set the Clan filter if the cat still belongs to a clan."),
        ("Why can I not get Moonstar or Spiritclaw?",
         "Moon, Star and Spirit are not used as prefixes in the books or in most roleplay groups, and -star belongs only to leaders. The generator excludes those combinations."),
        ("Can I still pick a coat colour?",
         "Yes. Coat colour narrows the prefix pool further, so a black villain gets soot, night and shadow words."),
    ],
    data_attrs=' data-rank="any" data-tone="dark" data-lock-tone="true" data-count="6" data-hide="tone" data-skip-ranks="kittypet,queen"',
    og_image="/images/Darkstripe.jpg",
    og_alt="Generated dark Warrior Cats names for villains and Dark Forest cats",
))

# ---------------------------------------------------------------- wcue
PAGES.append(page(
    slug="/name/wcue-warrior-cats-name-generator.html",
    nav_current="/name/wcue-warrior-cats-name-generator.html", depth=1,
    title="WCUE Name Generator - Short Warrior Cats Names for Roblox",
    desc="Generate short Warrior Cats names for Roblox Warrior Cats Ultimate Edition. Names are capped at 15 characters by default, follow the rank rules, and can be shortened further to fit a name tag.",
    h1="WCUE Short Name Generator",
    subtitle="Short Warrior Cats names that fit a Roblox Warrior Cats Ultimate Edition tag.",
    intro="""
<p>Roblox name tags leave little room, so long names get cut off. This page sets a
maximum length of 15 characters by default, and every result under that cap still follows
the rank rules.</p>
<p>Change the number in the <strong>Maximum length</strong> box if your tag needs
something shorter. The generator re-rolls until it finds names that fit.</p>
""",
    content="""
<h2>Getting a short name that still works</h2>
<p>Short names are harder than they look, because the rank suffix eats into the budget.
An apprentice needs <em>-paw</em> and a leader needs <em>-star</em>, so the prefix has to
be short enough to leave room.</p>
<ul class="rule-list">
<li>Lower the maximum length to force shorter prefixes.</li>
<li>Fix the prefix to a short word you already like, then compare suffixes within the cap.</li>
<li>Check the life stages: a short prefix has to survive all four stages, not just one.</li>
</ul>
<div class="callout"><strong>Tip.</strong> If a rank keeps coming back empty, widen the
clan or coat filter. The generator will not break the length cap to fill the page.</div>
""" + LIFE_BLOCK,
    faqs=[
        ("Why are the names capped at 15 characters?",
         "The default cap of 15 characters keeps names short enough for a Roblox Warrior Cats Ultimate Edition name tag. Change the number in the Maximum length box if you need a different limit."),
        ("Do short names still follow the naming rules?",
         "Yes. Kits still end in -kit, apprentices in -paw and leaders in -star. The generator re-rolls until it finds a name that fits both the rules and the length cap."),
        ("What happens if nothing fits the cap?",
         "The generator will not break the length cap to fill the page. Widen the clan or coat filter, or raise the maximum length slightly."),
        ("Can I pick a specific prefix?",
         "Yes. Type it into the Fix the prefix box. Short prefixes work best when the cap is tight."),
    ],
    data_attrs=' data-rank="any" data-count="10" data-maxlen="15"',
    og_image="/images/Acorntail.jpg",
    og_alt="Short Warrior Cats names generated for Roblox Warrior Cats Ultimate Edition",
))

# ---------------------------------------------------------------- meanings
PAGES.append(page(
    slug="/name/warrior-cats-name-generator-with-meanings.html",
    nav_current="/name/", depth=1,
    title="Warrior Cats Name Generator with Meanings - What Each Part Means",
    desc="A Warrior Cats name generator that explains every name. Each result shows what the prefix means, what the suffix means, and how the same prefix reads at every stage of the cat's life.",
    h1="Warrior Cats Name Generator with Meanings",
    subtitle="Every name broken into its prefix and suffix, with what each half means.",
    intro="""
<p>A name you can explain is a name that fits. This page generates names and shows the
meaning of both halves on every card, so you can tell a reader why your cat is called
what it is called.</p>
<p>The full prefix and suffix lists are below the generator, searchable by word or by
meaning, so you can check any name you already have.</p>
""",
    content="""
<h2>Why meanings matter when you name a character</h2>
<p>In the books the prefix describes the cat, and the suffix is what the clan chose to
honour. A writer who knows both can make the name do work in the story: a cat whose
prefix means a thorny thicket and whose suffix means a fighter's weapon behaves
differently from one with the same prefix and a suffix meaning a soft green frond.</p>
<p>Roleplay groups usually ask for the meaning too, so a card you can copy straight into
a character sheet saves a step.</p>
""" + RULES_BLOCK + LIFE_BLOCK,
    faqs=[
        ("What does the meaning on each card show?",
         "It shows what the prefix evokes and what the suffix honours. For a single-word loner or kittypet name it shows what the word means instead."),
        ("Can I search the prefix and suffix lists?",
         "Yes. The tables below the generator are searchable by word or by meaning, and the prefix table can be filtered by clan."),
        ("Do the meanings change the name?",
         "No. The meaning explains the name that was generated. Use the filters to steer the generator towards the meaning you want."),
        ("Can I copy a name with its meaning?",
         "Yes. The Copy profile button on each card copies the name, the rank, the meaning of both parts and the four life stages."),
    ],
    data_attrs=' data-rank="any" data-count="6" data-prefix-table="true" data-suffix-table="true"',
    og_image="/images/Beefern.jpg",
    og_alt="Generated Warrior Cats names with the meaning of each prefix and suffix",
))

# ---------------------------------------------------------------- checker
PAGES.append(page(
    slug="/name/warrior-cats-name-checker.html",
    nav_current="/name/warrior-cats-name-checker.html", depth=1,
    title="Warrior Cats Name Checker - Is Your Name Against the Rules?",
    desc="Paste a Warrior Cats name and check it against the books' naming rules. The checker flags wrong rank suffixes, body-part clashes, banned prefixes, human-made words and names that already belong to a book character.",
    h1="Warrior Cats Name Checker",
    subtitle="Paste a name you already have and see whether it breaks the rules.",
    intro="""
<p>Type any name into the box and press <strong>Check name</strong>. The checker splits it
into a prefix and a suffix and tells you what is wrong, if anything, and why.</p>
<p>Use it on names you wrote yourself, names another generator gave you, or names you are
considering for a roleplay character.</p>
""",
    content="""
<h2>What the checker looks for</h2>
<table class="tbl">
<tr><th>Check</th><th>Why it matters</th></tr>
<tr><td><strong>Rank suffix</strong></td><td>Only kits carry -kit, only apprentices carry -paw, and only leaders carry -star. A warrior with -paw is a mistake.</td></tr>
<tr><td><strong>Body-part clash</strong></td><td>The books avoid a prefix and suffix that are both body parts, which is why Tailheart does not exist.</td></tr>
<tr><td><strong>Banned prefixes</strong></td><td>Moon, Star and Spirit are not used as prefixes in the books or in most roleplay groups.</td></tr>
<tr><td><strong>Human-made words</strong></td><td>Clan cats only name things they could meet in the wild, so hammer, steel or clock do not belong.</td></tr>
<tr><td><strong>Existing characters</strong></td><td>If the name already belongs to a cat in the books, your character reads as a copy rather than an original.</td></tr>
</table>
<h2>Fixing a name the checker rejects</h2>
<p>Most problems are fixed by changing one half. A warrior with an apprentice suffix just
needs a warrior suffix. A body-part clash is solved by swapping either half. A name that
belongs to a book character is best replaced rather than adjusted, because a near-copy
reads as a reference to that character.</p>
<p>The generator on this page produces names that already pass every check, so if a name
keeps failing, roll a new one and compare.</p>
""" + RULES_BLOCK,
    faqs=[
        ("What does the checker flag?",
         "It flags the wrong rank suffix, a prefix and suffix that are both body parts, Moon, Star or Spirit used as a prefix, human-made words, and names that already belong to a character from the books."),
        ("Does a passing name mean the name is good?",
         "It means the name breaks no rules. Whether it suits your character is a judgement call, and the meaning on each generated card helps you make it."),
        ("Can I check a loner or kittypet name?",
         "Yes. Single-word names are treated as loner or kittypet names rather than being forced into a prefix and suffix."),
        ("Why is my name flagged as an existing character?",
         "Because it matches a cat from the books. Names that already belong to a published character make your own cat read as a copy, so the checker points it out."),
    ],
    data_attrs=' data-rank="any" data-count="3" data-checker="true"',
    og_image="/images/Cinderheart.jpg",
    og_alt="The Warrior Cats name checker showing a rule check on a submitted name",
))

# ---------------------------------------------------------------- prefix list
PAGES.append(page(
    slug="/name/warrior-cats-prefix-list.html",
    nav_current="/name/", depth=1,
    title="Warrior Cats Prefix List - Every Prefix with Meaning and Clan",
    desc="The complete Warrior Cats prefix list used by this generator. Search by word or meaning, filter by clan, and see which coat colour each prefix suits.",
    h1="Warrior Cats Prefix List",
    subtitle="Every prefix in the generator, searchable, with meaning, clan and coat.",
    intro="""
<p>A prefix is the first half of a Clan name, and it never changes once a cat is named.
This is the full list the generator draws from, with what each word means, which clan it
suits and which coat colour it fits.</p>
<p>Use the search box to look for a word or a meaning, and the clan filter to narrow the
list to one territory.</p>
""",
    content="""
<h2>What makes a usable prefix</h2>
<p>Every prefix here is something a cat could plausibly know: a plant, a weather pattern,
a piece of terrain, a prey animal or a pelt colour. Human-made objects are left out
entirely, which is why you will not find hammer, steel or glass in the list.</p>
<ul class="rule-list">
<li>Moon, Star and Spirit are excluded, because they are not used as prefixes.</li>
<li>Each prefix is tagged with the clan whose territory it fits, or marked Any when it
works everywhere.</li>
<li>The coat column shows which pelt colour the prefix naturally describes.</li>
</ul>
<h2>Using a prefix with the generator</h2>
<p>Copy a prefix from the table, paste it into the <strong>Fix the prefix</strong> box
above, and press Generate names. Every result keeps that prefix and shows a different
suffix, so you can compare combinations quickly.</p>
""" + RULES_BLOCK,
    faqs=[
        ("How many prefixes are in the list?",
         "The table shows every prefix the generator uses, and the counter under the search box tells you how many are visible out of the total."),
        ("Why are Moon, Star and Spirit missing?",
         "Because they are not used as prefixes in the books or in most roleplay groups. Moon still appears in the suffix list for medicine cats and queens."),
        ("Can I filter the list by clan?",
         "Yes. Use the clan filter next to the search box to narrow the list to one territory."),
        ("Can I use a prefix from this list in the generator?",
         "Yes. Paste it into the Fix the prefix box and every generated name will keep it."),
    ],
    data_attrs=' data-rank="any" data-count="3" data-prefix-table="true"',
    og_image="/images/Buzzardstar.jpg",
    og_alt="The full searchable list of Warrior Cats prefixes with meanings",
))

# ---------------------------------------------------------------- suffix list
PAGES.append(page(
    slug="/name/warrior-cats-suffix-list.html",
    nav_current="/name/", depth=1,
    title="Warrior Cats Suffix List - Every Suffix and Which Rank Uses It",
    desc="The complete Warrior Cats suffix list used by this generator. Search by word or meaning and see which ranks each suffix belongs to, from warriors to medicine cats.",
    h1="Warrior Cats Suffix List",
    subtitle="Every suffix in the generator, searchable, with meaning and the ranks that use it.",
    intro="""
<p>A suffix marks a cat's rank and, for warriors, what the clan chose to honour in them.
This is the full list the generator draws from, with what each word means and which ranks
may use it.</p>
<p>Three suffixes are fixed by rank and are not in the table: kits use <em>-kit</em>,
apprentices use <em>-paw</em>, and leaders use <em>-star</em>.</p>
""",
    content="""
<h2>Why some suffixes belong to some ranks</h2>
<p>Warriors receive suffixes that reflect pelt, skill or character, so the warrior pool is
the widest. Medicine cats avoid battle suffixes, because their role is healing rather
than fighting. Queens tend to receive softer suffixes. Elders keep the suffix they earned
as a warrior, and the elder pool leans towards rest, age and hard weather.</p>
<ul class="rule-list">
<li>Warriors draw from the widest pool, including fighting and pelt words.</li>
<li>Medicine cats never receive -claw, -fang, -bite or -strike.</li>
<li>Queens draw from softer words such as flower, petal, nest and honey.</li>
<li>Elders draw from words of rest, age and weather.</li>
</ul>
<h2>Using a suffix with the generator</h2>
<p>Copy a suffix from the table, paste it into the <strong>Fix the suffix</strong> box
above, and press Generate names. Every result keeps that suffix, so you can compare
prefixes against it.</p>
""" + RULES_BLOCK,
    faqs=[
        ("Why are -kit, -paw and -star not in the table?",
         "Because those three are fixed by rank rather than chosen. Kits always use -kit, apprentices always use -paw, and leaders always use -star."),
        ("Can medicine cats use -claw?",
         "No. Medicine cats avoid battle suffixes, so -claw, -fang, -bite and -strike are not in the medicine cat pool."),
        ("Can I search the list by meaning?",
         "Yes. The search box matches both the suffix and its meaning."),
        ("Can I use a suffix from this list in the generator?",
         "Yes. Paste it into the Fix the suffix box and every generated name will keep it."),
    ],
    data_attrs=' data-rank="any" data-count="3" data-suffix-table="true"',
    og_image="/images/Crookedstar.jpg",
    og_alt="The full searchable list of Warrior Cats suffixes with meanings and ranks",
))


if __name__ == "__main__":
    for p in PAGES:
        write(p["slug"], build(p))
    print("built", len(PAGES), "pages")
