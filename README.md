# Beets Bears

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/beets-bears"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

Black bears in the woods and brown bears in the conifers, built out of the polar bear the game already has. Hold out honey or a beetroot and a bear will stop meaning you harm.

![A polar bear, a black bear and a larger brown bear standing in a row, each with its cub beside it](screenshots/bears.jpg)

The game has exactly one bear, and it lives on the ice. Every forest in the world is empty of the one animal that ought to be the reason you look over your shoulder in it. This puts a bear in the woods, a bigger one in the pines, and gives you something to do about it other than kill it.

## The three bears

| Bear | Where | Size | Temper |
|------|-------|------|--------|
| Black Bear | forest, birch, dark oak, flower forest, jungle, sparse jungle | four-fifths of a polar bear | keeps away from people, fights only if you start it |
| Brown Bear | taiga, snowy taiga, both old growth taigas, grove, windswept forest | a quarter larger | a polar bear's temper, cubs and all |
| Polar Bear | unchanged | unchanged | unchanged |

## What it does

- **Hold out honey or a beetroot and a bear settles.** It lets go of whatever anger it was carrying, stops guarding its cubs against you, and will not start a fight. Hit it and the deal is off.
- **It is not taming.** With [better-companions](https://github.com/fatlard1993/better-companions) installed, the same two foods held out while crouching will also make a bear yours.
- **A bear is what it was born.** Cubs are whatever their parents were, and a black bear and a brown bear will not breed with each other.
- **Without [lets-cook](https://github.com/fatlard1993/lets-cook), a bear drops beef**; with it, that mod butchers them.

## Learn more

- [The bears](docs/bears.md): size and health, what each bear looks like, their spawn eggs, and where and how often they spawn.
- [Settling and keeping a bear](docs/settling.md): honey and beetroot, keeping one with better-companions, and what [block-tip](https://github.com/fatlard1993/block-tip) says about one.
- [Meat](docs/meat.md): what a bear drops, with lets-cook and without it.

## For server owners

Install it on the server alongside [Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical). Players need Pandorical, not this mod; it carries the client's half.

### Two new animals

The black bear and the brown bear are animals of their own, `beets-bears-justfatlard:black_bear` and `beets-bears-justfatlard:brown_bear`, and underneath each one is the polar bear's own code.

A command that looks for polar bears no longer finds them; ask for the bear by its own name. Anything that changes what a polar bear drops still changes what they drop, because each bear's loot is the polar bear's loot.

**Bears from an older world come along.** Before this, a black or brown bear was a polar bear wearing a `black_bear` or `brown_bear` tag. The first time one of those loads, it comes back as the bear it was meant to be: same spot, same health, same age, same name, still settled if you had settled it, still yours if it was yours.

### Pandorical

Pandorical is required on the server; the mod will not load without it. It is what tells a client to draw each new bear with its own body and coat, and what sends a polar bear in its place to a client that cannot draw it.

**Without Pandorical client-side**, a Java game cannot join: the bears and their eggs are new to the game, and the server's registry check turns away a game that lacks them. A Bedrock player let in through [Pandorical Geyser](https://github.com/fatlard1993/pandorical-geyser) still meets the bears, and they are still the right size, the right temper, carry the right drops and go by the right names. They are simply all polar bears to look at, because a plain polar bear at the right size is what is sent in their place: the size is the game's own scale attribute, and every client reads that.

### Development

Installing and the art pipeline are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
