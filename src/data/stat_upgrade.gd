class_name StatUpgrade
extends Resource
## An item that makes the Pokémon better, once per level.

## New ones go to the end, the files in data/items keep the number.
## Regeneration: share of the full health per second. Second wind: gets up so many more times. Critical and flinch: chances.
## Drain: share of the damage that heals. Expert: attacks that are very effective. Thorns: power of what hits back when somebody
## touches the leader. Young: defense as long as it can still evolve. Again: chance that an attack is ready at once.
## Type: attacks of `type`.
## Afar: less damage from everything but a touch. Ground: nothing that enemies leave there hurts. Balloon, smoke and throw: seconds
## until it works again. Count, size and stay: of the own attacks. Sharp: critical hits. Frozen: hits against who is frozen.
## Berries: what they heal. Emergency: share of the health, once in each arena. Pinch: attacks as long as little health is left.
## Treasures: so many more in each arena. Helpers: their attacks. Sludge: share of the health per second, heals poison types and
## hurts all others. Wound: share of the health per second that gets lost.
## Boss: damage to bosses. Dodge: chance that a hit does nothing. Steady: attacks after a while without a hit. Rage: attacks for a
## moment after one. Root: what the damage heals. Flee: speed as long as little health is left. Master: seconds until everybody in
## sight is beaten again. Shiny: so many more of them. Levels: at once. Training: levels of all attacks, at once.
## Only fused items have these. Shield: share of the health up to which healing beyond it protects. Blast: share of the last hit that
## those around a defeated enemy get. Finish: share of its health below which an enemy is defeated at once. Afflict: chance of `ailment`.
enum Stat {
	MAX_HP, ATTACK, DEFENSE, SPEED, HASTE, MAGNET, HEAL, REGENERATION, SECOND_WIND, CRITICAL, FLINCH, PHYSICAL, SPECIAL, DRAIN,
	EXPERT, THORNS, YOUNG, AGAIN, EXPERIENCE, TYPE, AFAR, GROUND, BALLOON, COUNT, SIZE, STAY, SHARP, FROZEN, BERRIES, EMERGENCY,
	PINCH, TREASURES, HELPERS, SMOKE, THROW, SLUDGE, WOUND, BOSS, DODGE, STEADY, RAGE, ROOT, FLEE, MASTER, SHINY, LEVELS, TRAINING,
	SHIELD, BLAST, FINISH, AFFLICT,
}

@export var title: String = "":
	get:
		return Say.text(title)
@export var text: String = "":
	get:
		return Say.text(text)
@export var icon: Texture2D
@export var stat: Stat = Stat.ATTACK
## Share per level: 0.1 is ten percent.
@export var amount: float = 0.1
## 0: as often as you like.
@export var most_levels: int = 5
## Only for Stat.TYPE.
@export var type: PokeType.Kind = PokeType.Kind.NORMAL
## What it changes as well, usually for the worse.
@export var other_stat: Stat = Stat.MAX_HP
@export var other_amount: float = 0.0
## Very strong, with a drawback that hurts. Never lies in a ball, only a card brings it.
@export var is_cursed: bool = false
## Coins. Only the market has it, neither a card nor a ball brings it. 0 for all others.
@export var price: int = 0
## Only for Stat.AFFLICT.
@export var ailment: MoveExtra.Kind = MoveExtra.Kind.BURN
## The two items of which it is made, each counts with its highest level. Empty for all others.
@export var first: StatUpgrade
@export var second: StatUpgrade


func is_fused() -> bool:
	return first != null and second != null


## What it adds to one value at this level, with its parts.
func worth(wanted: Stat, level: int) -> float:
	var sum: float = (amount * level if stat == wanted else 0.0) + (other_amount * level if other_stat == wanted else 0.0)
	return sum + first.worth(wanted, first.most_levels) + second.worth(wanted, second.most_levels) if is_fused() else sum
