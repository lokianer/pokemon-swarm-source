class_name Soundtrack
extends Node
## Decides what can be heard and when: it listens to the menus and to the round, and nobody else talks to the jukebox.
## The music belongs to the place where the player is, effects to what they do. In a swarm the jukebox itself takes care that
## it stays calm.

const _HOME: StringName = &"home"
const _BOOKS: StringName = &"dex"
const _CAMP: StringName = &"night_camp"
const _LOW: float = 0.25 # share of the health
const _GIANT: float = 0.82 # pitch of a boss, it is a large one of its kind
const _CANDY_STEP: float = 0.03 # one candy after the other sounds a little higher
const _CANDY_MOST: int = 12
const _CANDY_TIME: float = 0.7 # seconds until the next one starts from below

var _menus: Menus
var _field: Battlefield
var _place: StringName = _HOME # the piece of the round
var _leader: int = 0
var _level: int = 0
var _health: int = 0
var _helpers: int = 0
var _mood: Boss.Mood = Boss.Mood.WALK
var _paid: Array[int] = [] # families whose egg was already celebrated
var _candies: int = 0
var _since_candy: float = 0.0
var _spoken: int = 0 # the Pokémon whose cry the page has brought already
var _celebrated: int = 0 # the page of a result that had its fanfare
var _attacks: Array[StringName] = [] # one sound for each type

@onready var jukebox: Jukebox = $Jukebox


func _ready() -> void:
	for type: String in PokeType.Kind:
		_attacks.append(StringName("attack_" + type.to_lower()))


## Called once, when the menus have begun.
func begin(menus: Menus, settings: GameSettings) -> void:
	_menus = menus
	menus.flow.moved.connect(_on_moved)
	menus.flow.cry_wanted.connect(func(number: int) -> void: jukebox.play_cry(number))
	menus.flow.chosen.connect(func(_entry: StringName) -> void: jukebox.play_effect(&"confirm"))
	menus.flow.went_back.connect(func() -> void: jukebox.play_effect(&"cancel"))
	menus.flow.page_changed.connect(_on_page_changed)
	settings.changed.connect(_set_volumes.bind(settings))
	_set_volumes(settings)
	_on_page_changed(menus.flow.page())


## A new round. It has to be told before the round begins.
func follow(field: Battlefield) -> void:
	_field = field
	_leader = 0
	_level = 0
	_health = 0
	_helpers = 0
	_paid = []
	field.stage_started.connect(_on_stage_started)
	field.rift.world_changed.connect(_on_world_changed)
	field.species_changed.connect(_on_species_changed)
	field.state_changed.connect(_on_state_changed)
	field.experience_changed.connect(_on_experience_changed)
	field.health_changed.connect(_on_health_changed)
	field.helpers_changed.connect(_on_helpers_changed)
	field.family_counted.connect(_on_family_counted)
	field.boss_appeared.connect(_on_boss_appeared)
	field.boss_gone.connect(_on_boss_gone)
	field.fight.helpers_came.connect(_on_helpers_came)
	field.second_wind_used.connect(_on_second_wind_used)
	field.attacks.used.connect(func(slot: AttackSlot) -> void: jukebox.play_effect(_attacks[slot.attack.type]))
	field.attacks.struck.connect(_on_struck)
	field.swarm.defeated.connect(func(_enemy: Enemy) -> void: jukebox.play_effect(&"enemy_defeated"))
	field.pickups.collected.connect(_on_collected)


func card_marked() -> void:
	jukebox.play_effect(&"cursor")


func card_chosen() -> void:
	jukebox.play_effect(&"card")


func _process(delta: float) -> void:
	_since_candy += delta
	if _field == null:
		return
	var boss: Boss = _field.swarm.boss
	var mood: Boss.Mood = boss.mood if boss else Boss.Mood.WALK
	if mood != _mood and mood == Boss.Mood.WARN:
		jukebox.play_effect(&"warning")
	_mood = mood


func _set_volumes(settings: GameSettings) -> void:
	jukebox.music_volume = settings.music
	jukebox.effect_volume = settings.effects
	if not is_equal_approx(jukebox.cry_volume, settings.cries):
		jukebox.cry_volume = settings.cries
		if _menus.flow.marked() == &"cries":
			jukebox.play_cry(25)


#region The menus
func _on_moved(_entry: StringName) -> void:
	jukebox.play_effect(&"cursor")
	_speak(_menus.flow.page())


func _on_page_changed(page: MenuPage) -> void:
	var was_hushed: bool = jukebox.is_hushed
	jukebox.is_hushed = _menus.flow.is_in_round() and not (page is RoundPage or page is RestPage)
	if page is RoundPage:
		jukebox.play_music(_place)
	elif page is RestPage or page is NestPage:
		jukebox.play_music(_CAMP)
		if page is NestPage:
			_listen_to((page as NestPage).visit)
	elif page is ResultPage:
		_celebrate(page as ResultPage)
	elif _menus.flow.is_in_round():
		if page is StartPage and not was_hushed:
			jukebox.play_effect(&"pause")
	else:
		jukebox.play_music(_BOOKS if page is DexPage or page is SpeciesPage or page is PokemonPage or page is StatisticsPage else _HOME)
	_speak(page)


func _speak(page: MenuPage) -> void:
	var number: int = page.voice()
	if number > 0 and number != _spoken:
		jukebox.play_cry(number)
	_spoken = number


## The page of the result comes with every new look at it, the fanfare only once.
func _celebrate(page: ResultPage) -> void:
	if _celebrated == page.get_instance_id():
		return
	_celebrated = page.get_instance_id()
	if page.reward.opened_generation > 0:
		jukebox.play_fanfare(&"new_generation")
	elif page.reward.marks > 0:
		jukebox.play_fanfare(&"found")
	if jukebox.piece != &"victory":
		jukebox.play_music(_CAMP)


func _listen_to(visit: NestVisit) -> void:
	if not visit.went_on.is_connected(_on_hatching):
		visit.went_on.connect(_on_hatching.bind(visit))


func _on_hatching(part: NestVisit.Part, visit: NestVisit) -> void:
	match part:
		NestVisit.Part.CRACK_1, NestVisit.Part.CRACK_2, NestVisit.Part.CRACK_3:
			jukebox.play_effect(&"egg_crack", 1.0 + 0.12 * (part - NestVisit.Part.CRACK_1))
		NestVisit.Part.SHAPE:
			jukebox.play_effect(&"egg_hatch")
		NestVisit.Part.REWARD:
			if visit.result.number > 0:
				jukebox.play_effect(&"shiny" if visit.result.is_exciting() else &"egg_hatch")
				jukebox.play_cry(visit.result.number)
				jukebox.play_fanfare(&"new_generation" if visit.result.opened_generation > 0 else &"egg_hatched")
			else:
				jukebox.play_fanfare(&"found")
#endregion


#region The round
func _on_stage_started(_number: int, _stage: StageSetup, arena: ArenaData) -> void:
	_place = arena.music
	jukebox.play_music(_place)


func _on_world_changed(arena: ArenaData) -> void:
	_place = arena.music
	jukebox.play_music(_place)


func _on_species_changed(species: SpeciesData) -> void:
	if species.number == _leader and species.form == null: # only back from a mega form
		return
	if _leader > 0:
		jukebox.play_fanfare(&"evolved")
	_leader = species.number
	jukebox.play_cry(_leader)


func _on_state_changed(state: Battlefield.State) -> void:
	match state:
		Battlefield.State.EVOLVING:
			jukebox.play_music(&"evolution", true)
		Battlefield.State.CHOOSING, Battlefield.State.RUNNING:
			if jukebox.piece == &"evolution":
				jukebox.play_music(_place)
		Battlefield.State.ENDED:
			if _field.player.hp == 0:
				jukebox.play_effect(&"faint")


func _on_experience_changed(level: int, _points: int, _needed: int) -> void:
	if level > _level and _level > 0:
		jukebox.play_effect(&"level_up")
	_level = level


func _on_health_changed(hp: int, most: int) -> void:
	if hp < _health:
		jukebox.play_effect(&"hurt", 0.8)
		if hp > 0 and hp < most * _LOW and _health >= most * _LOW:
			jukebox.play_effect(&"low_health")
	_health = hp


func _on_helpers_changed(helpers: Array[Helper]) -> void:
	if helpers.size() > _helpers:
		jukebox.play_cry(helpers[-1].slot.helper.number)
	_helpers = helpers.size()


func _on_family_counted(number: int, defeated: int, price: int) -> void:
	if price > 0 and defeated == price and not number in _paid:
		_paid.append(number)
		jukebox.play_fanfare(&"found")


func _on_boss_appeared(number: int, is_legend: bool) -> void:
	_place = &"legendary_boss" if is_legend else &"boss"
	jukebox.play_music(_place, true)
	jukebox.play_cry(number, _GIANT)
	if _field.swarm.boss:
		_field.swarm.boss.shook.connect(func(_pixels: float) -> void: jukebox.play_effect(&"stomp"))
	for boss: Boss in _field.swarm.bosses():
		if not boss.roared.is_connected(_on_roared):
			boss.roared.connect(_on_roared.bind(boss))


func _on_helpers_came() -> void:
	for boss: Boss in _field.swarm.called:
		jukebox.play_cry(boss.species.number, _GIANT)
		boss.roared.connect(_on_roared.bind(boss))


func _on_roared(boss: Boss) -> void:
	jukebox.play_cry(boss.species.number, _GIANT)


func _on_boss_gone(was_beaten: bool) -> void:
	_place = &"victory" if was_beaten and (_field.setup.mode == RoundMode.Kind.JOURNEY or _field.setup.challenge and not _field.setup.is_endless()) else _field.world.arena.music
	jukebox.play_music(_place, _place == &"victory")
	if was_beaten:
		jukebox.play_effect(&"boss_defeated")


func _on_second_wind_used() -> void:
	jukebox.play_effect(&"heal")
	jukebox.play_cry(_leader)


func _on_struck(enemy: Enemy, slot: AttackSlot, _amount: int) -> void:
	var effectiveness: float = PokeType.effectiveness(slot.attack.type, enemy.species.types)
	jukebox.play_effect(&"super_effective" if effectiveness > 1.0 else &"not_effective" if effectiveness < 1.0 else &"hit")


func _on_collected(kind: Pickups.Kind, _value: int) -> void:
	if kind == Pickups.Kind.BERRY:
		jukebox.play_effect(&"heal")
		return
	_candies = mini(_candies + 1, _CANDY_MOST) if _since_candy < _CANDY_TIME else 0
	_since_candy = 0.0
	jukebox.play_effect(&"candy", 1.0 + _CANDY_STEP * _candies)
#endregion
