class_name StartPage
extends MenuPage
## The start menu: the round stands still in the light of the own Pokémon.


func title() -> String:
	return Say.text("PAUSE")


func rows() -> Array[Array]:
	return [[&"resume"], [&"values", &"attacks"], [&"dex", &"settings"], [&"put_aside"], [&"give_up"]]


func heights() -> Array[float]:
	return [54.0, 52.0, 46.0, 50.0, 71.0]


func splits() -> Array[float]:
	return [1.0, 0.47, 0.44, 1.0, 1.0]


func kind(entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.DARK if entry == &"give_up" else RoundPosters.light(field)


func look(entry: StringName) -> EntryLook:
	var light: PokeType.Kind = kind(entry)
	var record: SpeciesRecord = RoundPosters.leader(field)
	match entry:
		&"resume":
			return EntryLook.make(Say.text("WEITER"), Lettering.LARGE, [Say.text("%s, Level %d") % [record.title, field.progress.shown()]], light, RoundPosters.picture(field))
		&"values":
			return EntryLook.make(Say.text("WERTE"), Lettering.MEDIUM, [Say.text("%d/%d KP") % [field.player.hp, field.player.max_hp]], light,
					RoundPosters.picture(field), float(field.player.hp) / field.player.max_hp)
		&"attacks":
			return EntryLook.make(Say.text("ATTACKEN"), Lettering.MEDIUM, [Say.text("%d gelernt") % field.attacks.slots.size()], light,
					field.attacks.slots[0].attack.icon if field.attacks.slots else null)
		&"dex":
			return EntryLook.make(Say.text("POKÉDEX"), Lettering.SMALL,
					[Say.text("%d von %d") % [profile.owned_in(profile.open_generation()), SpeciesBook.of_generation(profile.open_generation()).size()]], light)
		&"settings":
			return EntryLook.make(Say.text("EINSTELLUNGEN"), Lettering.SMALL, [Say.text("Musik %s") % LocalText.percent(profile.settings.music)], light)
		&"put_aside":
			return EntryLook.make(Say.text("INS HAUPTMENÜ"), Lettering.SMALL, [Say.text("Die Runde wird gespeichert")], light)
		&"give_up":
			return EntryLook.make(Say.text("RUNDE BEENDEN"), Lettering.MEDIUM, [Say.text("Ohne Bonus für diese Etappe")], light)
	return super(entry)


func poster(entry: StringName) -> Poster:
	match entry:
		&"values": return RoundPosters.values(field)
		&"attacks": return RoundPosters.attacks(field)
		&"put_aside": return RoundPosters.put_aside(field)
		&"give_up": return RoundPosters.give_up(field)
		&"dex":
			var found: Poster = RoundPosters.pause(field)
			found.kicker = Say.text("POKÉDEX")
			found.headline = "%d/%d" % [profile.owned_in(profile.open_generation()), SpeciesBook.of_generation(profile.open_generation()).size()]
			found.lines = [Say.text("Generation %d") % profile.open_generation()]
			return found
		&"settings":
			var set_to: Poster = RoundPosters.pause(field)
			set_to.kicker = Say.text("MUSIK")
			set_to.headline = LocalText.percent(profile.settings.music)
			set_to.lines = [Say.text("Geräusche %s") % LocalText.percent(profile.settings.effects)]
			return set_to
	return RoundPosters.pause(field)


func choose(entry: StringName) -> void:
	match entry:
		&"resume": flow.back_to_round()
		&"values": flow.open(ValuesPage.new())
		&"attacks": flow.open(AttacksPage.new())
		&"dex": flow.open(DexPage.new())
		&"settings": flow.open(SettingsPage.new())
		&"put_aside": flow.put_aside()
		&"give_up": flow.open(GiveUpPage.new())
