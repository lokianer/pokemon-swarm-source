class_name RivalBook
extends RefCounted
## What there is to know about the rival: whom it can have as its partner, and what beating it is worth.

## So many wins bring the egg of its partner, and again after so many more.
const WINS_FOR_EGG: int = 5
## First stages of those that somebody begins a journey with.
const _PARTNERS: Array[int] = [1, 4, 7, 152, 155, 158, 252, 255, 258, 387, 390, 393, 495, 498, 501, 650, 653, 656, 722, 725, 728, 810, 813, 816, 906, 909, 912]


## The three that a journey through this generation begins with.
static func starters(generation: int) -> Array[int]:
	return _PARTNERS.filter(func(number: int) -> bool: return SpeciesBook.since(number) == generation)


static func partners(generation: int) -> Array[int]:
	return _PARTNERS.filter(func(number: int) -> bool: return SpeciesBook.since(number) <= generation)


## Whether this win, counted from 1, brings an egg.
static func brings_egg(win: int) -> bool:
	return win > 0 and win % WINS_FOR_EGG == 0
