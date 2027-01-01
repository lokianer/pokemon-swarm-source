class_name RoundReward
extends RefCounted
## What a round brought, in the order the screens show it.

## Levels that went into the nest, how many of them for beaten bosses, and what the nest held before: 62 + 77.
var levels: int = 0
var bonus: int = 0
var levels_before: int = 0
## How many of them are for tasks of the professor, and which ones this round has finished.
var research: int = 0
var tasks: Array[ResearchTask] = []
## Coins that went into Profile.purse.
var coins: int = 0
## Tasks of the Mastery that this round has finished, by national number: Array[Mastery.Task].
var mastery: Dictionary[int, Array] = {}
## Attacks that have reached a new rank: MoveMastery.Rank by the key of the move.
var ranks: Dictionary[String, int] = {}
## Marks that were filled. They wait in Profile.nest.
var marks: int = 0
## National numbers that joined in this round, by evolution or as a beaten legend.
var new_species: Array[int] = []
## Owned before, but shiny only since this round.
var new_shinies: Array[int] = []
## Families with an egg that came closer, new eggs first, then the nearest.
var families: Array[FamilyStep] = []
## Legends that were bosses in this round.
var legends: Array[LegendStep] = []
## Records that fell.
var records: Array[PlayerRecord] = []
## Families whose next egg hatches shiny, because a shiny one was beaten.
var bright_eggs: Array[int] = []
## Badges that were won, by GymBook number.
var badges: Array[int] = []
## Place in the list of the best runs of its mode, 0 for none.
var place: int = 0
## The best try of a challenge so far.
var is_best_try: bool = false
## The longest daily round of its day so far.
var is_best_of_day: bool = false
## Who has won a crown in the finale, 0 for nobody or if it had one already.
var crowned: int = 0
## For a win against an Elite Four or in a finale, else null.
var hall: HallEntry
## Generation that opened because of this round, 0 if none.
var opened_generation: int = 0
