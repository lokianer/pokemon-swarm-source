class_name ArenaOffer
extends RefCounted
## One of the three recommended arenas before a round and at every rest. They change only by playing.

enum Kind { NEXT_GOAL, PINNED, SURPRISE }

var kind: Kind = Kind.SURPRISE
var arena: StringName = &""
## "Drachenhöhle"
var title: String = ""
## Types of its grounds, the main one first.
var types: Array[PokeType.Kind] = []
## Species it is about, 0 for the surprise.
var number: int = 0
## Why it is worth going there, one German sentence.
var sentence: String = ""
## Who lives there and who is the boss, ready to be played.
var stage: StageSetup
## Who should lead there. At a rest it does not matter any more.
var leader: int = 0
