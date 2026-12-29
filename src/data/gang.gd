class_name Gang
extends RefCounted
## A gang that challenges the leader in the middle of a stage: how it is called, who walks around for it, and whom they have
## with them. A gang comes once the player has a starter of its generation.

## On the arrows to its Pokémon.
var letter: String
var generation: int
## Pictures of its grunts in assets/people. They come as a pair.
var grunts: Array[String]
## First stages of those that the grunts have.
var families: Array[int]
## Its head comes alone, more seldom, and with stronger ones.
var head: String
var head_families: Array[int]

var _german: String
var _english: String
var _head_german: String
var _head_english: String

static var _all: Array[Gang] = []


static func all() -> Array[Gang]:
	if _all.is_empty():
		_add(1, "R", ["Team Rocket"], "rocket", [19, 23, 27, 41, 52, 66, 88, 96, 104, 109], ["Giovanni"], "giovanni", [29, 32, 50, 52, 95, 111, 115])
		_add(2, "R", ["Team Rocket"], "rocket", [19, 23, 41, 43, 88, 96, 109, 198, 215, 228], ["Apollo", "Archer"], "archer", [23, 41, 43, 109, 198, 215, 228])
		_add(3, "M", ["Team Magma"], "magma", [41, 74, 109, 218, 261, 322, 324, 343], ["Marc", "Maxie"], "maxie", [41, 109, 218, 261, 322, 324, 343])
		_add(3, "A", ["Team Aqua"], "aqua", [41, 72, 88, 261, 278, 318, 320, 341], ["Adrian", "Archie"], "archie", [41, 72, 88, 261, 318, 320, 341])
		_add(4, "G", ["Team Galaktik", "Team Galactic"], "galactic", [41, 198, 228, 265, 431, 434, 436, 453], ["Zyrus", "Cyrus"], "cyrus", [129, 198, 215, 228, 436, 453, 431])
		_add(5, "P", ["Team Plasma"], "plasma", [504, 509, 551, 557, 562, 568, 574, 624], ["G-Cis", "Ghetsis"], "ghetsis", [535, 562, 602, 624, 626, 633])
		_add(6, "F", ["Team Flare"], "flare", [23, 41, 228, 309, 316, 453, 667, 686], ["Flordelis", "Lysandre"], "lysandre", [129, 198, 228, 619, 667, 679])
		_add(7, "S", ["Team Skull"], "skull", [41, 88, 96, 167, 568, 747, 757, 759], ["Bromley", "Guzma"], "guzma", [123, 127, 204, 283, 595, 767])
		_add(8, "Y", ["Team Yell"], "yell", [453, 509, 559, 827, 848, 859, 877, 1057], ["Nezz", "Piers"], "piers", [434, 559, 686, 848, 859, 1057])
		_add(9, "S", ["Team Star"], "star", [56, 88, 209, 228, 316, 322, 324, 453, 624, 965], ["Cosima", "Penny"], "penny", [133, 133, 133, 133, 133, 133])
		_all.make_read_only()
	return _all


## Those that can come to somebody who has starters of these generations.
static func of_generations(generations: Array[int]) -> Array[Gang]:
	return all().filter(func(gang: Gang) -> bool: return gang.generation in generations)


func title() -> String:
	return _english if Say.is_english else _german


func head_title() -> String:
	return _head_english if Say.is_english else _head_german


## Names in both languages, or a single one that is the same in both.
static func _add(since: int, sign_letter: String, names: Array[String], pictures: String, own: Array[int], heads: Array[String], head_picture: String, heads_own: Array[int]) -> void:
	var gang: Gang = Gang.new()
	gang.generation = since
	gang.letter = sign_letter
	gang._german = names[0]
	gang._english = names[-1]
	gang.grunts = [pictures + "_m", pictures + "_f"]
	gang.families = own
	gang.head = head_picture
	gang._head_german = heads[0]
	gang._head_english = heads[-1]
	gang.head_families = heads_own
	_all.append(gang)
