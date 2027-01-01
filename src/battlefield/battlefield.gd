class_name Battlefield
extends Node2D
## One round: stage after stage with waves, a boss and a rest, until somebody goes home or falls.
## Everything others need to know leaves as a signal.

signal state_changed(state: State)
## The first stage has the number 1.
signal stage_started(number: int, stage: StageSetup, arena: ArenaData)
signal species_changed(species: SpeciesData)
signal health_changed(hp: int, max_hp: int)
## What is left to spend, -1 where nothing costs any.
signal coins_changed(left: int)
signal experience_changed(level: int, points: int, needed: int)
signal clock_changed(seconds: int)
signal score_changed(defeated: int)
## `damage` is what each attack does in a second against a crowd.
signal build_changed(slots: Array[AttackSlot], items: Dictionary[StatUpgrade, int], damage: PackedInt32Array)
## Which part of all damage of the round each attack of the leader has done, once a second.
signal shares_changed(shares: PackedFloat32Array)
signal helpers_changed(helpers: Array[Helper])
signal cards_offered(cards: Array[Card])
## How often the cards that come now can be drawn again and how many of them can be locked.
signal choices_changed(redraws: int, locks: int)
signal message(text: String)
## The first one of a stage has the number 1.
signal wave_started(number: int, count: int)
## First stages that live on the ground under the feet, at most three. The one the stage is about comes first.
signal families_changed(numbers: Array[int])
## One more of a family whose egg is still missing was defeated. The egg costs `price` of them.
signal family_counted(number: int, defeated: int, price: int)
## Whole seconds until the boss of this stage comes, 0 when it is there. Who it is stands in StageSetup.boss.
signal boss_expected(seconds: int)
signal boss_appeared(number: int, is_legend: bool)
signal boss_health_changed(share: float)
## The fight goes on at once and somebody else is the next boss, without a new stage.
signal boss_changed(number: int)
## Beaten, or fled with its wounds as legends do.
signal boss_gone(was_beaten: bool)
## The leader fell and got up again. That happens once in a round.
signal second_wind_used
## The boss is beaten and nothing presses: now go_on() or go_home().
signal rest_started(so_far: RoundResult)
signal round_ended(result: RoundResult)

enum State { READY, RUNNING, CHOOSING, EVOLVING, PAUSED, ENDING, RESTING, TRAVELLING, ENDED }

const _LAND: int = 2 # how worlds are made, higher with every change: a saved round has another one then
const _THORNS_PUSH: float = 150.0
const _TOUCH_POWER: float = 30.0 # of the hit that burning and poison are measured by
const _POINTS: Dictionary[StatSheet.Point, String] = { StatSheet.Point.HEALTH: "KP", StatSheet.Point.ATTACK: "Angriff", StatSheet.Point.DEFENSE: "Verteidigung", StatSheet.Point.SPEED: "Tempo" }
const START: Vector2 = Vector2(8, 60)
const _PUFF: Texture2D = preload("res://assets/effects/hit.png")
const _SPLASH: Texture2D = preload("res://assets/effects/water.png")
const _BURST: Color = Color("b48cff")

@export var round_data: RoundData
@export_group("Feel")
## An attack of a boss costs so many times as much as a touch.
@export var boss_power: float = 3.0

var state: State = State.READY
## Seconds of fighting, over all stages.
var clock: float = 0.0
var setup: RoundSetup
var stage: StageSetup
var waves: WaveDirector
var sheet: StatSheet
var progress: Progress
var director: Director
## How many times the leader can still get up again.
var second_winds: int = 0
var hand: CardHand = CardHand.new(self)
var fight: BossFight = BossFight.new(self)
var shape: LeaderForm = LeaderForm.new(self)
var finds: Finds = Finds.new(self)
var visits: Visits = Visits.new(self)
var places: Places
var alphas: Alphas
var rift: Rift
## Only in RoundMode.DEFENSE.
var egg: GuardedEgg
var log_book: RoundLog
var dice: RandomNumberGenerator = RandomNumberGenerator.new()
## Seconds in which everything holds its breath.
var pause: float = 0.0
## Families that everybody knows of.
var living_here: Array[int] = []

var _usual: StatSheet # of somebody in the middle of everything, at the level of the leader
var _second: int = -1
var _part: int = 0 # of the stage: 0 to 5 are the waves, then comes the boss
var _expected: int = -1 # seconds until the boss that everybody knows of
var _families: FamilyCount
var _ground: GroundData # under the feet
var _ground_time: float = 0.0 # seconds on it
var _lost: float = 0.0 # share of the full health, in this wave
var _is_stage_done: bool = false # the boss is gone, only the rest is left
var _went_home: bool = false
var _wait: float = 0.0 # seconds until the ending or the way is over
var _next_stage: StageSetup
var _treasures: Treasures = Treasures.new()
var held: HeldItems = HeldItems.new(self)
var _sky: ArenaSky = ArenaSky.new()
var _land_seed: int = 0
var _arena: ArenaData
var _until_boss: float = 0.0 # seconds in which the next boss is waited for, in a round with nothing but bosses

@onready var world: World = $World
@onready var pickups: Pickups = $Pickups
@onready var marks: GroundMarks = $Marks
@onready var player: Player = $Actors/Player
@onready var swarm: Swarm = $Actors/Swarm
@onready var helpers: Helpers = $Actors/Helpers
@onready var attacks: Attacks = $Attacks
@onready var fire: EnemyFire = $Fire
@onready var traces: BossTraces = $Traces
@onready var effects: Effects = $Effects
@onready var numbers: DamageNumbers = $Numbers
@onready var spotlight: Spotlight = $Spotlight
@onready var hud: FieldHud = $Hud


func _ready() -> void:
	places = Places.new(self, $Actors as Node2D)
	alphas = Alphas.new(self)
	rift = Rift.beside(self, $Actors as Node2D)
	species_changed.connect(hud.show_leader)
	player.health_changed.connect(health_changed.emit)
	player.evolved.connect(_on_player_evolved)
	player.lost.connect(_on_player_hurt)
	swarm.touched.connect(_on_enemy_touched)
	swarm.defeated.connect(_on_enemy_defeated)
	swarm.guarded_touched.connect(func(enemy: Enemy) -> void: egg.hurt(enemy.touch * round_data.egg_touch))
	swarm.shiny_came.connect(func(enemy: Enemy) -> void: say(Say.text("Schillerndes %s!") % enemy.species.title))
	pickups.collected.connect(finds.collect)
	attacks.changed.connect(tell_build)
	attacks.burst.connect(func(at: Vector2, reach: float) -> void: marks.spread(at, reach, _BURST, 0.3, 5.0))
	player.mended.connect(func(points: int) -> void: numbers.show_text(player.middle() - Vector2(0, 10), "+%d" % points, Finds.HEALED, false))
	attacks.struck.connect(_on_enemy_struck)
	hand.offered.connect(cards_offered.emit)
	hand.choices_changed.connect(choices_changed.emit)
	fight.health_changed.connect(boss_health_changed.emit)
	helpers.changed.connect(func() -> void: helpers_changed.emit(helpers.present))


## Prepares a round. The same setup and the same input give the same round.
func begin(new_setup: RoundSetup) -> void:
	_prepare(new_setup)
	player.start(sheet.species, sheet.max_hp())
	_tell_everything()
	sheet.is_young = _can_evolve()
	attacks.learn(AttackBook.first_for(sheet.record))
	log_book.learned(attacks.slots[0].attack.key)
	_open_stage(setup.stage)
	_give_gift()
	if setup.is_rush():
		gift_levels(round_data.rush_level - progress.level)
		_await_boss()


## What the lottery has brought for this round.
func _give_gift() -> void:
	var item: StatUpgrade = Lottery.item(setup.gift) if setup.gift else null
	if item:
		take_item(item)
		say(Say.text("Aus dem Glückslos: %s") % item.title)


## Everything that is needed to go on later exactly from here, empty if this is no moment for that. See RoundMemory.
func remember() -> Dictionary:
	if state == State.ENDED or player.hp <= 0:
		return {}
	if not rift.before().is_empty():
		return rift.before()
	var boss: Boss = swarm.boss
	return {
		"version": RoundMemory.VERSION,
		"setup": RoundMemory.of_setup(setup),
		"stage": RoundMemory.of_stage(stage),
		"result": RoundMemory.of_result(log_book.copy()),
		"is_stage_done": _is_stage_done,
		"is_resting": state == State.RESTING or state == State.TRAVELLING, # on the way to the next arena nothing has happened yet
		"is_rising": state == State.CHOOSING or state == State.EVOLVING,
		"clock": clock,
		"waves": waves.to_table(),
		"director": director.factor,
		"level": progress.level,
		"values": StatSheet.Point.values().map(sheet.point),
		"form": shape.form.key if shape.form else "",
		"form_clock": shape.clock,
		"is_changed": sheet.species.form != null,
		"points": progress.points,
		"species": sheet.species.number,
		"hp": player.hp,
		"second_winds": second_winds,
		"treasures": _treasures.to_table(),
		"held": held.to_table(),
		"attacks": attacks.slots.map(func(slot: AttackSlot) -> Array: return [slot.attack.key, slot.level]),
		"items": sheet.items.keys().map(func(item: StatUpgrade) -> Array: return [_name_of(item), sheet.items[item]]),
		"helpers": helpers.present.map(func(helper: Helper) -> Array: return [helper.species.number, helper.slot.level]),
		"lost": _lost,
		"learned": finds.learned,
		"families": _families.to_table(),
		"land": _LAND,
		"places": places.to_table(),
		"alpha": alphas.to_table(),
		"rift": rift.to_table(),
		"egg": egg.to_table() if egg else {},
		"at": [player.position.x, player.position.y],
		"drops": pickups.to_list(),
		"enemies": swarm.to_list(),
		"boss": fight.to_table(boss),
		"partner": fight.to_table(swarm.partner),
		"called": fight.to_list(),
		"has_called": fight.has_called,
		"fallen_hp": fight.fallen_hp,
		"was_hurt": fight.was_hurt,
	}.merged(hand.to_table())


## Goes on with a round that was put aside, from a file or straight from remember(). Says whether that was possible. The first
## step of the player sets it going.
func resume(run: Dictionary) -> bool:
	var data: Dictionary = SaveFile.as_read(run) # a copy, because reading takes things out of it
	if not RoundMemory.is_usable(data):
		return false
	var current: StageSetup = RoundMemory.stage_from(SaveFile.take_table(data, "stage"))
	_prepare(RoundMemory.setup_from(SaveFile.take_table(data, "setup"), current))
	log_book.take_over(RoundMemory.result_from(SaveFile.take_table(data, "result")))
	clock = SaveFile.take_float(data, "clock")
	director.factor = SaveFile.take_float(data, "director", director.factor)
	second_winds = SaveFile.take_int(data, "second_winds")
	hand.restore(data)
	_restore_leader(data)
	_restore_team(data)
	_tell_everything()
	tell_build()
	waves.restore(SaveFile.take_table(data, "waves"))
	places.remember(SaveFile.take_table(data, "places"))
	_open_stage(current, false, RoundMemory.place(data.get("at")))
	if SaveFile.take_int(data, "land") < _LAND: # the world looks different now, there may be water
		player.position = world.free_near(world.shore_near(player.position), WorldGenerator.SOLID | WorldGenerator.WET)
		player.reset_physics_interpolation()
		helpers.gather(player)
		world.keep_around(view(), true)
	_restore_stage(data)
	dice.state = SaveFile.take_text(data, "dice").to_int()
	_restore_moment(data)
	return true


func _restore_leader(data: Dictionary) -> void:
	progress.level = clampi(SaveFile.take_int(data, "level"), round_data.start_level, round_data.highest_level)
	if progress.is_at_the_top():
		sheet.restore_points(SaveFile.take_list(data, "values"))
		progress.beyond = sheet.all_points()
	progress.points = maxi(0, SaveFile.take_int(data, "points"))
	if progress.is_at_the_top(): # older versions kept all points there
		progress.points = mini(progress.points, progress.needed())
	finds.learned = SaveFile.take_float(data, "learned")
	sheet.species = SpeciesData.leader(SaveFile.take_int(data, "species"), setup.shiny)
	shape.restore(data)
	sheet.level = progress.level
	_usual.level = progress.level
	sheet.is_young = _can_evolve()
	for one: Array in RoundMemory.pairs(data, "items"): # in the order in which they were taken
		for item: StatUpgrade in round_data.upgrades + round_data.fusions:
			if one[0] == _name_of(item):
				sheet.items[item] = one[1]
	_share_items()
	held.restore(SaveFile.take_table(data, "held"))
	player.start(sheet.species, sheet.max_hp())
	player.hurt_to(SaveFile.take_int(data, "hp"))


## Attacks and helpers.
func _restore_team(data: Dictionary) -> void:
	for known: Array in RoundMemory.pairs(data, "attacks"):
		var attack: AttackData = AttackBook.for_key(known[0] as String)
		if attack:
			attacks.learn(attack, known[1] as int)
	if attacks.slots.is_empty():
		attacks.learn(AttackBook.first_for(sheet.record))
	for helper: Array in RoundMemory.pairs(data, "helpers"):
		if not RoundMemory.species([(helper[0] as String).to_int()]).is_empty():
			helpers.add((helper[0] as String).to_int(), player, progress.level, helper[1] as int)


## Who and what is there, once the arena is open.
func _restore_stage(data: Dictionary) -> void:
	_lost = SaveFile.take_float(data, "lost")
	_families.restore(SaveFile.take_table(data, "families"))
	pickups.restore(SaveFile.take_list(data, "drops"))
	alphas.restore(SaveFile.take_table(data, "alpha"))
	rift.restore(SaveFile.take_table(data, "rift"))
	if egg:
		egg.restore(SaveFile.take_table(data, "egg"))
		swarm.guarded = egg
	swarm.restore(SaveFile.take_list(data, "enemies"))
	var boss: Dictionary = SaveFile.take_table(data, "boss")
	if not boss.is_empty():
		fight.restore(boss, stage.boss)
		fight.fallen_hp = SaveFile.take_int(data, "fallen_hp")
		fight.was_hurt = data.get("was_hurt") != false # older versions do not know
		var partner: Dictionary = SaveFile.take_table(data, "partner")
		if stage.partner > 0 and not partner.is_empty():
			fight.restore(partner, stage.partner)
		fight.has_called = SaveFile.take_bool(data, "has_called")
		for one: Variant in SaveFile.take_list(data, "called"):
			var helper: Dictionary = one if one is Dictionary else {}
			var number: int = SaveFile.take_int(helper, "number")
			if stage.is_finale and number in round_data.finale_helpers:
				fight.restore(helper, number, true)
		boss_appeared.emit(stage.boss, stage.boss_is_legend)
	_treasures.restore(SaveFile.take_table(data, "treasures"))


## The state it was in: a rest, a choice, the end of a fight or the fight itself.
func _restore_moment(data: Dictionary) -> void:
	var subjects: Array = SaveFile.take_list(data, "hand")
	_is_stage_done = SaveFile.take_bool(data, "is_stage_done")
	if _is_stage_done:
		hud.hide_title()
	if SaveFile.take_bool(data, "is_resting"):
		enter(State.RESTING)
		rest_started.emit(so_far())
	elif SaveFile.take_bool(data, "is_rising"):
		hud.hide_title()
		hand.lay_out(subjects)
	elif _is_stage_done:
		pickups.pull_all()
		_wait = round_data.ending_time
		enter(State.ENDING)


## Stops without an end, because the round goes on another time. Take what remember() gives before.
func put_aside() -> void:
	enter(State.ENDED)


## The same round for a new one and for one that goes on.
func _prepare(new_setup: RoundSetup) -> void:
	setup = new_setup
	dice.seed = setup.world_seed
	log_book = RoundLog.new(setup)
	progress = Progress.new(round_data)
	sheet = StatSheet.new(SpeciesData.leader(setup.leader, setup.shiny), round_data.start_level)
	_usual = StatSheet.new(SpeciesData.leader(round_data.usual_species), round_data.start_level)
	sheet.trained = 1.0 + round_data.badge_attack * setup.badges + Prestige.BONUS * setup.stars
	sheet.sturdy = 1.0 + round_data.heart_health * setup.hearts + Prestige.BONUS * setup.stars
	if setup.has_rule(Challenge.Rule.HALF_HEALTH):
		sheet.sturdy *= Challenge.HALF
	swarm.haste = Challenge.HASTE if setup.has_rule(Challenge.Rule.FAST_ENEMIES) else 1.0
	player.can_heal = not setup.has_rule(Challenge.Rule.NO_HEALING)
	sheet.perks = setup.perks
	attacks.second_colours = setup.second_colours
	player.is_radiant = setup.stars >= Prestige.RADIANT
	sheet.ability = AbilityBook.of(setup.leader)
	sheet.nature = NatureBook.find(setup.nature)
	waves = WaveDirector.new(round_data, dice)
	director = Director.new(setup.director, round_data)
	second_winds = round_data.second_winds
	held = HeldItems.new(self)
	_treasures.more = 0
	hand.begin()
	swarm.setup(world, dice)
	pickups.world = world
	swarm.most = round_data.most_enemies
	swarm.most_on_top = round_data.most_on_top
	attacks.setup(player, swarm, effects, numbers, dice)
	fire.setup(self)
	traces.setup(self)
	helpers.setup(attacks, setup.helpers, round_data.helper_share, setup.shiny_helpers)


func _tell_everything() -> void:
	species_changed.emit(sheet.species)
	helpers_changed.emit(helpers.present)
	health_changed.emit(player.hp, player.max_hp)
	coins_changed.emit(places.coins() if not setup.is_even() and _has_places() else -1)
	score_changed.emit(log_book.count())
	clock_changed.emit(floori(clock))
	tell_experience()


static func _name_of(item: StatUpgrade) -> String:
	return item.resource_path.get_file().get_basename()


## Leaves the rest for another arena. The Pokémon stays as it is.
func go_on(next: StageSetup) -> void:
	if state != State.RESTING:
		return
	_next_stage = next
	_wait = round_data.travel_time
	hud.close_curtain()
	enter(State.TRAVELLING)


## Ends the round: at a rest as a full success, from the start menu with whatever is done.
func go_home() -> void:
	if state in [State.RESTING, State.PAUSED, State.READY, State.CHOOSING]:
		_went_home = state == State.RESTING
		_end()


## What the round has brought up to now. It never changes afterwards.
func so_far() -> RoundResult:
	var result: RoundResult = log_book.copy()
	result.won = result.won or _went_home
	result.seconds = floori(clock)
	result.level = progress.shown()
	result.species = sheet.species
	result.director = director.factor
	if swarm.boss and swarm.boss.alive and not stage.is_finale:
		RoundLog.wounded(result, swarm.boss.species.number, fight.lost_share())
	return result


## The part of the world that can be seen.
func view() -> Rect2:
	var size: Vector2 = get_viewport_rect().size
	return Rect2(player.position + player.glance - size * 0.5, size)


func set_move(direction: Vector2) -> void:
	player.move = direction
	if state == State.READY and direction.length() > 0.3:
		hud.hide_title()
		if _sky.text() and not _is_stage_done:
			say(_sky.text())
		enter(State.RUNNING)


func toggle_pause() -> void:
	if state == State.RUNNING:
		enter(State.PAUSED)
	elif state == State.PAUSED:
		enter(State.RUNNING)


## Where the stage stands, for the start menu.
func progress_text() -> String:
	if stage.is_finale:
		return Say.text("Finale")
	if setup.is_rush() or waves.is_boss_time():
		return Say.text("Etappe %d") % waves.stage
	return Say.text("Welle %d von %d, Boss in %s") % [waves.part() + 1, round_data.waves.size(), Lettering.minutes(ceili(waves.until_boss()))]


func _physics_process(delta: float) -> void:
	match state:
		State.RUNNING:
			marks.step(delta)
			if pause > 0.0:
				pause -= delta
				fight.look_at_legend()
			else:
				_step(delta)
				if player.hp == 0 and state == State.RUNNING:
					_fall()
		State.EVOLVING:
			player.step_evolution(delta)
		State.ENDING:
			attacks.clear() # not at the last blow itself, that one comes out of the attacks
			fire.clear()
			traces.clear()
			marks.step(delta)
			_wait -= delta
			pickups.leaves_berries = player.hp >= player.max_hp and not _is_stage_done
			pickups.step(delta, player.position, 0.0, view())
			if finds.ask_about_machine() or finds.open_ball():
				return
			if _wait <= 0.0 and not (_is_stage_done and pickups.are_flying()):
				_leave_fight()
		State.TRAVELLING:
			_wait -= delta
			if _wait <= 0.0 and rift.is_on_the_way():
				rift.arrive()
				hud.open_curtain()
				enter(State.RUNNING)
			elif _wait <= 0.0:
				waves.begin_stage(waves.stage + 1)
				if _next_stage.is_finale:
					_await_boss()
				_open_stage(_next_stage)
				hud.open_curtain()


## A new arena, nobody and nothing is there yet. The first step of the player starts the stage.
func _open_stage(next: StageSetup, is_new: bool = true, place: Vector2 = START) -> void:
	stage = next
	if is_new:
		held.arrive()
		log_book.arrived_in(stage.arena)
	_is_stage_done = false
	_part = -1
	_expected = -1
	fight.begin()
	_ground = null
	living_here = []
	_families = FamilyCount.new(stage, setup.generation)
	_families.counted.connect(family_counted.emit)
	_lost = 0.0
	attacks.clear()
	fire.clear()
	traces.clear()
	marks.clear()
	pickups.clear()
	finds.balls = 0
	swarm.clear()
	swarm.wildlife = Wildlife.new(stage, setup.generation, round_data, dice)
	swarm.wildlife.luck = 1.0 + sheet.bonus(StatUpgrade.Stat.SHINY)
	var beaten: Dictionary[int, int] = log_book.defeated_kinds()
	for number: int in beaten:
		swarm.wildlife.note_beaten(number, beaten[number])
	visits.plan()
	_treasures.begin(round_data, setup.world_seed, waves.stage, setup.is_wide() and not stage.is_finale and not setup.has_rule(Challenge.Rule.NO_ITEMS), place)
	visits.plan_rare()
	if stage.boss == 0 and setup.mode != RoundMode.Kind.SAFARI:
		stage.boss = swarm.wildlife.boss()
	if is_new and not stage.is_finale:
		stage.partner = fight.partner()
	swarm.wildlife.load_pictures(visits.families())
	_land_seed = setup.world_seed if waves.stage == 0 or setup.mode != RoundMode.Kind.JOURNEY else absi(hash(Vector2i(setup.world_seed, waves.stage)))
	_arena = ArenaBook.find(stage.arena)
	if _arena == null: # the stage names one that is not there
		_arena = ArenaBook.pick(_land_seed)
	_choose_sky()
	world.begin(_land_seed, _arena, _sky)
	places.begin(waves.stage, place, _has_places() and _are_places_fair(), is_new)
	alphas.plan(waves.stage, place, _has_places())
	rift.plan(waves.stage, _has_places())
	_stand_at(place)
	_put_egg()
	hud.show_map(world, place, _treasures.hidden, {}, places.colours(), places.is_all_known)
	hud.show_title(_arena.title, Say.text("Bewegen zum Weiterspielen") if not is_new else Say.text("Bewegen zum Starten") if waves.stage == 0 else Say.text("Finale") if stage.is_finale else Say.text("Etappe %d") % (waves.stage + 1), _arena.main_type)
	stage_started.emit(waves.stage + 1, stage, _arena)
	_watch_time()
	_watch_ground(round_data.ground_time)
	enter(State.READY)


## Somewhere in the world that is there now.
func _stand_at(place: Vector2) -> void:
	player.position = place
	player.reset_physics_interpolation()
	helpers.gather(player)
	world.keep_around(view(), true)


func _put_egg() -> void:
	swarm.guarded = null
	if egg:
		egg.queue_free()
		egg = null
	if setup.mode == RoundMode.Kind.DEFENSE:
		egg = GuardedEgg.beside(self, $Actors as Node2D)
		egg.position = world.free_near(player.position - Vector2(0, 30), WorldGenerator.SOLID | WorldGenerator.WET)
		swarm.guarded = egg


## Leaves the fight for another world, see Rift.
func travel() -> void:
	_wait = round_data.travel_time
	hud.close_curtain()
	enter(State.TRAVELLING)


## Another land without anybody in it, for as long as a visit takes.
func show_land(world_seed: int, arena: ArenaData, sky: ArenaSky, place: Vector2) -> void:
	attacks.clear()
	fire.clear()
	traces.clear()
	marks.clear()
	pickups.clear()
	swarm.clear()
	world.begin(world_seed, arena, sky)
	_stand_at(place)


func return_to_land(place: Vector2) -> void:
	show_land(_land_seed, _arena, _sky, place)


func _step(delta: float) -> void:
	clock += delta
	if floori(clock) != _second:
		_second = floori(clock)
		clock_changed.emit(_second)
		log_book.pass_second(_second)
		shares_changed.emit(log_book.shares_of(attacks.slots))
	sheet.health = float(player.hp) / player.max_hp
	sheet.defeated = log_book.count()
	player.step(delta, sheet.speed(), world)
	if egg:
		egg.hold(player)
		egg.step(delta)
	var seen: Rect2 = view()
	world.keep_around(seen.merge(Rect2(egg.position - seen.size * 0.5, seen.size)) if egg else seen)
	if rift.is_inside:
		rift.step_inside(delta, seen)
		if state == State.RUNNING:
			hud.show_map(world, player.position, [], pickups.shining())
	else:
		_step_stage(delta, seen)
	if state != State.RUNNING:
		return
	swarm.step(delta, player, seen)
	if state != State.RUNNING:
		return
	fire.step(delta, seen)
	traces.step(delta)
	helpers.step(delta, player, progress.level)
	shape.step(delta)
	held.step(delta)
	attacks.step(delta, sheet)
	if state != State.RUNNING:
		return
	if swarm.boss:
		fight.step(delta)
		if state != State.RUNNING:
			return
	pickups.leaves_berries = player.hp >= player.max_hp
	pickups.step(delta, player.position, sheet.pickup_radius(), seen)
	if finds.has_blast:
		finds.blast(seen)
	if finds.ask_about_machine() or finds.open_ball() or not rift.is_inside and places.enter():
		return
	if egg and egg.is_lost():
		_lose_egg()
		return
	if progress.can_rise():
		_level_up()


## What happens only in the land of the stage, not behind a rift.
func _step_stage(delta: float, seen: Rect2) -> void:
	var orders: Array[WaveDirector.Order] = waves.step(delta, swarm.enemies.size())
	if stage.is_finale:
		orders.clear()
	for order: WaveDirector.Order in orders:
		measure_out(order)
		var kind: SpeciesData = swarm.spawn(order, player, seen)
		if order.rush and kind and not swarm.horde: # that one has been told already
			say(visits.swarm_text(kind.record().first_stage(setup.generation).number, order.level, order.level))
	_watch_time()
	visits.watch_horde()
	_watch_ground(delta)
	_families.step(delta)
	_until_boss -= delta
	if waves.is_boss_time() and setup.mode == RoundMode.Kind.SAFARI:
		waves.begin_stage(0)
	elif swarm.boss == null and waves.is_boss_time() and _until_boss <= 0.0:
		fight.start(seen)
	visits.step(delta, seen)
	_treasures.step(seen, world, pickups)
	alphas.step(delta, seen)
	hud.show_map(world, player.position, balls(), pickups.shining().merged(alphas.marks()).merged(rift.marks()), places.colours(), places.is_all_known)
	places.step(delta, seen)
	rift.step(delta)


func _choose_sky() -> void:
	_sky = ArenaSky.over(ArenaBook.find(stage.arena) if ArenaBook.find(stage.arena) else ArenaBook.pick(setup.world_seed), round_data, setup.world_seed, waves.stage, setup.date)
	swarm.wildlife.ghosts = _sky.ghosts(round_data)
	sheet.sky = _sky.weather
	sheet.sky_power = round_data.weather_power
	if not attacks.slots.is_empty():
		tell_build()


## Tells which wave it is and when the boss comes. The director looks back at every wave that is over.
func _watch_time() -> void:
	if waves.part() != _part:
		if _part >= 0:
			director.after_wave(_lost)
		_part = waves.part()
		_lost = 0.0
		if egg and _part > 0:
			_mend_egg()
		if not waves.is_boss_time():
			wave_started.emit(_part + 1, round_data.waves.size())
	var seconds: int = ceili(waves.until_boss())
	if seconds != _expected and not stage.is_finale:
		_expected = seconds
		boss_expected.emit(seconds)


## Tells who lives under the feet, as soon as it is clear that the leader stays there for a moment.
func _watch_ground(delta: float) -> void:
	var ground: GroundData = world.ground_at(player.position)
	_ground_time = _ground_time + delta if ground == _ground else delta
	_ground = ground
	if _ground_time < round_data.ground_time:
		return
	var living: Array[int] = swarm.wildlife.families_on(ground.types)
	if swarm.horde:
		living = [swarm.horde]
	if living != living_here:
		living_here = living
		families_changed.emit(living)


## Says how strong the enemies of an order are at this moment.
func measure_out(order: WaveDirector.Order) -> void:
	var minutes: float = waves.minutes()
	order.level = round_data.wild_level_at(minutes, setup.generation)
	order.strength = round_data.toughness_at(minutes) * director.toughness() * round_data.grade_health[setup.grade]
	order.touch = round_data.touch_at(minutes) * director.touch() * round_data.grade_touch[setup.grade]
	if swarm.horde:
		order.strength *= round_data.horde_strength
		order.touch *= round_data.horde_strength


func _level_up() -> void:
	var is_beyond: bool = progress.is_at_the_top()
	progress.rise()
	if is_beyond:
		say(Say.text("Level %d: %s +1") % [progress.shown(), Say.text(_POINTS[sheet.add_point(dice)])])
	sheet.level = progress.level
	_usual.level = progress.level
	player.set_max_hp(sheet.max_hp())
	tell_experience()
	tell_build()
	if is_beyond and CardDeck.is_complete(hand.situation()): # nothing interrupts the round any more
		carry_on()
	else:
		hand.offer_evolution()


func evolve(into: SpeciesData) -> void:
	say(Say.text("%s entwickelt sich!") % sheet.species.title)
	spotlight.shine_on(player)
	player.evolve(into)
	enter(State.EVOLVING)


func _on_player_evolved() -> void:
	var before: String = sheet.species.title
	sheet.species = player.species
	sheet.is_young = _can_evolve()
	log_book.evolved_into(sheet.species.number)
	player.set_max_hp(sheet.max_hp())
	player.heal(player.max_hp)
	spotlight.fade()
	hud.flash()
	effects.sparkle(player.middle(), 8, 22.0)
	species_changed.emit(sheet.species)
	tell_build()
	say(Say.text("%s wurde zu %s!") % [before, sheet.species.title])
	hand.offer_evolution()


func _can_evolve() -> bool:
	return not sheet.record.evolutions_with(setup.generation).is_empty()


func take_item(item: StatUpgrade) -> void:
	match item.stat:
		StatUpgrade.Stat.HEAL:
			player.heal(ceili(player.max_hp * item.amount))
			return
		StatUpgrade.Stat.LEVELS:
			gift_levels(roundi(item.amount))
			tell_experience()
			return
		StatUpgrade.Stat.TRAINING:
			for slot: AttackSlot in attacks.slots.duplicate():
				if not slot.is_complete():
					attacks.learn(slot.attack)
			return
		StatUpgrade.Stat.SECOND_WIND:
			second_winds += roundi(item.amount)
	sheet.add(item)
	_share_items()
	player.set_max_hp(sheet.max_hp())
	tell_build()


## Two complete items become one that can do what both could, and something of its own.
func fuse_items(fused: StatUpgrade) -> void:
	if fused.stat == StatUpgrade.Stat.SECOND_WIND:
		second_winds += roundi(fused.amount)
	sheet.fuse(fused)
	_share_items()
	player.set_max_hp(sheet.max_hp())
	tell_build()


## What items change for somebody else than the leader.
func _share_items() -> void:
	if swarm.wildlife: # not yet while a saved round comes back
		swarm.wildlife.luck = 1.0 + sheet.bonus(StatUpgrade.Stat.SHINY)
	helpers.power = 1.0 + sheet.bonus(StatUpgrade.Stat.HELPERS)
	_treasures.more = roundi(sheet.bonus(StatUpgrade.Stat.TREASURES))


## Items and the stone, with their levels.
func carried() -> Dictionary[StatUpgrade, int]:
	var all: Dictionary[StatUpgrade, int] = sheet.items.duplicate()
	if shape.form and shape.form.stone:
		all[shape.form.stone] = 1
	return all


## What an item does. That of a stone depends on the form.
func item_text(item: StatUpgrade) -> String:
	if item.is_fused():
		return item.text + " " + FusedItems.origin(item)
	if item.stat == StatUpgrade.Stat.REGENERATION:
		return Figures.healing(sheet)
	return shape.form.text() if shape.form and item == shape.form.stone else item.text


## Back to where the level-up came from: the fight, or the moment after it.
func carry_on() -> void:
	enter(State.ENDING if _is_stage_done else State.RUNNING)


func _on_player_hurt(share: float) -> void:
	_lost += share
	fight.was_hurt = fight.was_hurt or swarm.boss != null and share > 0.0


func _on_enemy_touched(enemy: Enemy) -> void:
	if player.is_safe() or state != State.RUNNING:
		return
	if enemy.species.touch_type == PokeType.Kind.WATER:
		effects.play(_SPLASH, 4, player.middle(), 14.0)
	hurt_player(hit_by(enemy, enemy.touch), false, true)
	held.touched_by(enemy)
	var thorns: float = sheet.bonus(StatUpgrade.Stat.THORNS)
	if thorns > 0.0 and state == State.RUNNING:
		var way: Vector2 = (enemy.position - player.position).normalized()
		swarm.hurt(enemy, _back(enemy, thorns), way * _THORNS_PUSH)
	if sheet.ability and sheet.ability.effect == AbilityBook.Effect.TOUCH and state == State.RUNNING and enemy.alive and dice.randf() < sheet.ability.amount:
		attacks.ailments.afflict(sheet.ability.about[0] as MoveExtra.Kind, enemy, _back(enemy, _TOUCH_POWER), null)


## Damage to somebody who touches the leader.
func _back(enemy: Enemy, strength: float) -> int:
	return maxi(1, roundi(strength * sheet.attack() / enemy.species.defense))


## What a hit costs: a share of the health that is usual at this level, more or less by attack, defense and types.
## So a high health value of the leader pays off, and so does every level of an item.
func hit_by(enemy: Enemy, share: float) -> DamageRules.Hit:
	return hit_with(enemy, share, enemy.species.touch_type)


## The same with an attack of another type.
func hit_with(enemy: Enemy, share: float, type: PokeType.Kind) -> DamageRules.Hit:
	var strength: float = enemy.species.attack / _usual.species.defense * _usual.defense()
	if setup.is_rush():
		share *= round_data.league_harm if setup.mode == RoundMode.Kind.LEAGUE else round_data.rush_harm
	share *= sheet.weather(type) * sheet.harm_from(type)
	var values: SpeciesRecord = enemy.species.record()
	var category: MoveRecord.Category = StatSheet.SPECIAL if values.special_attack > values.attack else StatSheet.PHYSICAL
	return DamageRules.hit(share * _usual.max_hp(), type, strength, enemy.species.types, sheet.defense(category), sheet.species.types)


func hurt_player(hit: DamageRules.Hit, is_small: bool = false, is_touch: bool = false) -> void:
	if setup.mode == RoundMode.Kind.SAFARI or not is_small and (held.dodges() or held.catches()):
		return
	var amount: int = hit.amount if is_touch else maxi(1, roundi(hit.amount * (1.0 - sheet.bonus(StatUpgrade.Stat.AFAR))))
	player.hurt(amount, is_small)
	if not is_small:
		held.was_hit()
	numbers.show_text(player.middle() - Vector2(0, 10), str(amount), Color("ff6a58"), hit.effectiveness > 1.0)


## A wave is over. A ball comes after every second one.
func _mend_egg() -> void:
	egg.heal(round_data.egg_heal)
	if _part % 2 == 0:
		pickups.leave(egg.position + Vector2.from_angle(dice.randf() * TAU) * dice.randf_range(50.0, 120.0), Pickups.Kind.BALL, 0)


## The round is over, whoever still stands.
func _lose_egg() -> void:
	say(Say.text("Das Ei ist kaputt!"))
	effects.play(_PUFF, 5, egg.position - Vector2(0, 12), 26.0)
	egg.visible = false
	_wait = round_data.ending_time
	hud.hide_boss()
	enter(State.ENDING)


## No health is left: the leader gets up again, or the round is over.
func _fall() -> void:
	if second_winds > 0:
		_catch_breath()
		return
	director.after_wave(1.0)
	player.fall()
	_wait = round_data.ending_time
	hud.hide_boss()
	enter(State.ENDING)


## Once in a round it gets up again and throws everybody back.
func _catch_breath() -> void:
	second_winds -= 1
	player.revive(ceili(player.max_hp * round_data.second_wind_heal))
	player.protect(round_data.second_wind_safe)
	swarm.throw_back(player.position, round_data.second_wind_reach)
	pause = round_data.second_wind_pause
	player.shake(4.0)
	for i: int in 3:
		marks.spread(player.position, round_data.second_wind_reach * (1.0 + i * 0.35), Palette.GOLD, 0.5 + 0.2 * i, 7.0)
	effects.sparkle(player.middle(), 10, 18.0)
	say(Say.text("Wiederbelebt!"))
	second_wind_used.emit()


func _on_enemy_struck(enemy: Enemy, slot: AttackSlot, amount: int) -> void:
	log_book.damaged(slot.attack, mini(amount, enemy.hp))


func _on_enemy_defeated(enemy: Enemy) -> void:
	log_book.defeated(enemy.species.number)
	_families.add(enemy.species.number)
	fire.leave_cloud(enemy, view())
	swarm.wildlife.note_beaten(enemy.species.number)
	if enemy.species.shiny:
		log_book.beat_shiny(enemy.species.number)
		effects.sparkle(enemy.middle(), 8, 16.0)
		say(Say.text("Schillerndes %s besiegt!") % enemy.species.title)
	if enemy.has_trainer:
		visits.lose(enemy)
		places.lose(enemy)
	alphas.lose(enemy)
	rift.lose(enemy)
	if enemy.is_rare:
		pickups.leave(enemy.position + Vector2(0, 12), Pickups.Kind.BALL, 0)
	score_changed.emit(log_book.count())
	effects.play(_PUFF, 5, enemy.middle(), 22.0, false, enemy.species.picture_scale)
	pickups.leave(enemy.position, Pickups.Kind.EXPERIENCE, enemy.species.experience)
	if dice.randf() < round_data.berry_chance and player.can_heal:
		pickups.leave(enemy.position + Vector2(8, 4), Pickups.Kind.BERRY, 0)
	else:
		finds.leave(enemy.position)
	if enemy is Boss:
		say(Say.text("%s ist besiegt!") % enemy.species.title)
		if fight.is_decided_by(enemy as Boss):
			finish_stage(true)
		else:
			fight.lose(enemy as Boss)


## The boss is gone. Everybody else goes too, and everything that lies around comes flying to the leader.
func finish_stage(was_beaten: bool) -> void:
	if _is_stage_done or state != State.RUNNING:
		return
	if stage.is_finale:
		log_book.won_finale(swarm.boss.species.number, fight.clock, fight.was_hurt)
	else:
		log_book.fought_boss(swarm.boss.species.number, fight.lost_share(), fight.clock, was_beaten, fight.was_hurt)
	if was_beaten and stage.gym:
		log_book.won_badge(stage.gym)
		say(Say.text("Orden von %s erhalten!") % GymBook.find(stage.gym).title)
	hud.hide_boss()
	if setup.is_endless() or setup.is_rush() and setup.challenge == null and waves.stage + 1 < round_data.rush_bosses:
		_go_on_at_once(was_beaten)
		return
	_is_stage_done = true
	_wait = round_data.ending_time
	visits.stop()
	alphas.forget()
	rift.close()
	for enemy: Enemy in swarm.enemies.duplicate():
		effects.play(_PUFF, 5, enemy.middle(), 14.0)
		swarm.remove(enemy)
	pickups.pull_all()
	boss_gone.emit(was_beaten)
	enter(State.ENDING)


## No rest: the next stage begins here and now, with another boss at its end.
func _go_on_at_once(was_beaten: bool) -> void:
	boss_gone.emit(was_beaten)
	pickups.pull_experience()
	player.heal(ceili(player.max_hp * (round_data.rush_heal if setup.is_rush() else round_data.endless_heal)))
	swarm.forget_boss()
	waves.begin_stage(waves.stage + 1)
	visits.plan()
	swarm.wildlife.load_pictures(visits.families())
	_choose_sky()
	world.change_sky(_sky)
	if _sky.text():
		say(_sky.text())
	_part = -1
	_expected = -1
	fight.begin()
	_lost = 0.0
	RoundMode.put_boss(stage, RoundMode.boss_at(setup, waves.stage, dice))
	boss_changed.emit(stage.boss)
	_treasures.begin(round_data, setup.world_seed, waves.stage, setup.is_wide() and not setup.has_rule(Challenge.Rule.NO_ITEMS), player.position)
	places.go_on(waves.stage, player.position, _has_places() and _are_places_fair())
	alphas.plan(waves.stage, player.position, _has_places())
	rift.plan(waves.stage, _has_places())
	if egg:
		egg.heal(round_data.egg_boss_heal)
	world.keep_around(view(), true)
	visits.plan_rare()
	if setup.is_rush():
		gift_levels(round_data.rush_step)
		_await_boss()


## Those that nobody has seen yet and those on the ground.
func balls() -> Array[Vector2]:
	return _treasures.hidden + pickups.balls()


## Not where only bosses come, and not where nobody fights.
func _has_places() -> bool:
	return setup.is_wide() and setup.mode != RoundMode.Kind.SAFARI and not (stage and stage.is_finale)


## Most of them give items or health.
func _are_places_fair() -> bool:
	return not setup.has_rule(Challenge.Rule.NO_ITEMS) and not setup.has_rule(Challenge.Rule.NO_HEALING)


## The waves are over before they have begun.
func _await_boss() -> void:
	waves.skip()
	_until_boss = round_data.rush_pause


## At the top all of them together are one full bar.
func gift_levels(count: int) -> void:
	for level: int in range(progress.level, mini(progress.level + count, round_data.highest_level)):
		progress.add(round_data.points_for(level))
	if progress.is_at_the_top():
		progress.add(progress.needed())


## The moment after the last blow is over.
func _leave_fight() -> void:
	if player.hp == 0 or egg and egg.is_lost():
		_end()
	elif progress.can_rise():
		_level_up()
	elif setup.is_rush() or setup.challenge or stage.is_finale:
		_went_home = true
		_end()
	else:
		player.heal(ceili(player.max_hp * round_data.rest_heal))
		enter(State.RESTING)
		rest_started.emit(so_far())


func _end() -> void:
	var result: RoundResult = so_far()
	hud.dim(0.5)
	enter(State.ENDED)
	round_ended.emit(result)


func enter(next: State) -> void:
	state = next
	state_changed.emit(next)


func say(text: String) -> void:
	hud.show_banner(text)
	message.emit(text)


func tell_experience() -> void:
	experience_changed.emit(progress.shown(), progress.points, progress.needed())


func tell_build() -> void:
	var damage: PackedInt32Array = []
	for slot: AttackSlot in attacks.slots:
		damage.append(maxi(1, roundi(sheet.force_of(slot.attack, slot.level))))
	build_changed.emit(attacks.slots, carried(), damage)
	shares_changed.emit(log_book.shares_of(attacks.slots))
