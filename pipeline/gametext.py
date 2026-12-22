"""Render a card's text as the game shows it outside battle, from the decoded tables.

The client stores a card's description with placeholders that the game fills from the card's
skill effects (`link_skill_eff_id`, indexed from 0). "+%" marks a value that gets a percent sign
when its effect is a damage, shield or heal coefficient (`COEFF_EFFS`), and not otherwise:

  #result_damage_N#, #result_coeff_ev_N#   effect N's value, +% (220%; 2 for 2 Morale)
  #result_damage_noecv_N#                  the same
  #result_ev_N#, #ev_N#, #basic_ev_N#      effect N's value
  #result_*pct_off*_N#                     effect N's value, the percent sign in the text
  #result_ecv_N#, #ecv_N#, #final_ecv_N#   effect N's hit count (also #basic_ecv_N#)
  #result_ectc_N#, #ectc_N#                effect N's card count
  #ecdv0_N#, #basic_ecdv0_N#               effect N's condition value 0 (also #result_ecdv0_N#)
  #result_coeff_ecdv0_N#                   the same, +%
  #ecdcv0_N#                               effect N's condition count value 0
  #run_pct_N#                              effect N's chance, with a percent sign
  #dmg_attr_leech_shield_N#                the P of effect N's DMG_ATTR_LEECH_SHIELD_PCT_P
  #dmg_attr_leech_hp_N#                    the P of effect N's DMG_ATTR_LEECH_HP_PCT_P
  #during_<kind>_N_M#                      <kind> of the effect that effect N links as its
                                           during-effect M (during_eff_M_link_skill_eff_id)
  #cs_ev_N_M#                              value of effect M of the status effect N applies;
  #cs_ecv_N_M#, #cs_ectc_N_M#              its hit count, card count,
  #cs_ecdv0_N_M#, #cs_run_pct_N_M#         condition value 0, chance (with a percent sign)
  #during_cs_ev_N_0#                       value of effect 0 of the status that effect N's
                                           during-effect 0 applies
  #cs_tv_max_<status id>#                  that status's most stacks (overlay_value_max)
  #skill_eff_ev_<effect id>#               the value of the skill effect with that id
  #final_ectc_N#, #hand_count# and others  counts the game knows only in battle: 0 (IN_BATTLE)
  #cs_tv_<status id>#                      a status's stacks: 0, in a sum or not
  #n_result_damage_N# and others           a figure the game adds in battle: nothing (BATTLE_NOTE)
  #condition_value_stack_N_M#,             the running count the game adds after "for each" in
  #condition_count_value_stack_N_M#        battle: nothing (BATTLE_NOTE); the client's own outside-
                                           battle texts (desc_outgame) leave it out, and so does
                                           BWIKI; inside a sum the text is left out
  #match_comb_char#, #own_char#            the assigned combatant: the words the client's own
                                           outside-battle texts use (`assigned`, from the caller)
  {cal}expr{/}                             a sum the game works out in battle; counts are 0 here,
                                           and so is a status's stacks (#cs_tv_<status id>#)
  $Word$, ^TRIGGER^                        keyword; trigger label from the tooltip table
  <cc>, <u>, [fc], [nfc], [cfc]            colour and underline marks, dropped

The text is the card's `desc_outgame` (written for outside battle) where it has one, else its
`desc`. A tag with a count, TALENT_EXHAUST_2, takes its label from the tag's _N title ("Exhaust #
exhaust_count#") with the count filled in.

A placeholder this module cannot fill raises Unresolved: the page then leaves that text out,
never shows a guess. `render()` is the only entry point.
"""

import re


class Unresolved(Exception):
    pass


def _effects(card, se):
    ids = [i for i in card.get("link_skill_eff_id", "[]").strip("[]").split(",") if i]
    return [se.get(i) for i in ids]


def _eff(effs, n):
    if n >= len(effs) or effs[n] is None:
        raise Unresolved(f"effect {n} missing")
    return effs[n]


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise Unresolved(f"not a number: {v!r}")
    return str(int(f)) if f == int(f) else f"{f:g}"


def _cs_value(effs, n, m, cs, se, field="eff_value"):
    e = _eff(effs, n)
    ids = [i for i in e.get("link_cs_id", "[]").strip("[]").split(",") if i]
    if not ids or ids[0] not in cs:
        raise Unresolved(f"effect {n} has no status")
    sub = [i for i in cs[ids[0]].get("link_skill_eff_id", "[]").strip("[]").split(",") if i]
    if m >= len(sub) or sub[m] not in se:
        raise Unresolved(f"status effect {m} missing")
    return _num(se[sub[m]].get(field))


# A field of effect M of the status that effect N applies: #<kind>_N_M#.
CS_FIELD = {"cs_ev": "eff_value", "cs_ecv": "eff_count_value", "cs_ectc": "eff_card_target_count",
            "cs_ecdv0": "eff_condition_value_0", "cs_run_pct": "run_pct"}

# A field of effect N: #<kind>_N#. The second item says when a percent sign follows.
FIELD = {k: ("eff_value", "coeff") for k in ("result_damage", "result_coeff_ev", "result_damage_noecv")}
FIELD |= {k: ("eff_value", None) for k in ("result_ev", "ev", "basic_ev", "result_coeff_pct_off_ev", "result_damage_pct_off")}
FIELD |= {k: ("eff_count_value", None) for k in ("result_ecv", "ecv", "final_ecv", "basic_ecv")}
FIELD |= {k: ("eff_card_target_count", None) for k in ("result_ectc", "ectc")}
FIELD |= {k: ("eff_condition_value_0", None) for k in ("ecdv0", "basic_ecdv0", "result_ecdv0")}
FIELD |= {"result_coeff_ecdv0": ("eff_condition_value_0", "coeff"),
          "ecdcv0": ("eff_condition_count_value_0", None), "run_pct": ("run_pct", "always")}
# A percentage carried in the name of one of effect N's attributes: #<kind>_N#.
ATTR = {"dmg_attr_leech_shield": "LEECH_SHIELD", "dmg_attr_leech_hp": "LEECH_HP"}

# Effects whose value is a percentage of a stat; a coefficient placeholder adds "%" only for these.
COEFF_EFFS = {"SKILL_EFF_DMG", "SKILL_EFF_DMG_IGNORE_COND", "SKILL_EFF_SHIELD", "SKILL_EFF_CURE"}


def _pct(e):
    return "%" if e.get("eff") in COEFF_EFFS else ""


def _attr_pct(e, name):
    attrs = [a for a in e.get("eff_attr", "[]").strip("[]").split(",") if a]
    found = [m.group(1) for a in attrs if (m := re.fullmatch(f"DMG_ATTR_{name}_PCT_(\\d+)", a))]
    if len(found) != 1:
        raise Unresolved(f"attr {name} in {attrs}")
    return found[0]


# Counts the game knows only in battle; outside battle it shows 0.
IN_BATTLE = {"final_ectc", "hand_count", "hand_count_except_char", "hand_connect_count", "bind_count"}
# A worked-out figure the game adds after a value in battle; outside battle it shows nothing.
BATTLE_NOTE = {"n_result_damage", "n_result_vt_mul", "n_final_ecv", "n_result_vt_ecv_mul",
               "condition_value_stack", "condition_count_value_stack"}
# Words the caller gives in the page's language: the assigned combatant.
ASSIGNED = {"match_comb_char", "own_char"}


def _during(effs, n, m, se):
    """The effect that effect N links as its during-effect M (`during_eff_M_link_skill_eff_id`)."""
    d = _eff(effs, n).get(f"during_eff_{m}_link_skill_eff_id")
    if not d or d == "none" or d not in se:
        raise Unresolved(f"effect {n} has no during-effect {m}")
    return se[d]


def _fill(m, effs, cs, se, assigned=None):
    full = m.group(0)[1:-1]
    if full in ASSIGNED:
        if not assigned:
            raise Unresolved(full)
        return assigned
    if full.startswith("cs_tv_") and not full.startswith("cs_tv_max_"):
        if full[len("cs_tv_"):] not in cs:
            raise Unresolved(full)
        return "0"
    if full.startswith("cs_tv_max_"):
        st = cs.get(full[len("cs_tv_max_"):])
        if st is None:
            raise Unresolved(full)
        return _num(st.get("overlay_value_max"))
    parts = full.split("_")
    idx = []
    while parts and parts[-1].isdigit():
        idx.insert(0, int(parts.pop()))
    kind = "_".join(parts)
    if not kind:
        raise Unresolved(full)
    if kind in IN_BATTLE:
        return "0"
    if kind in BATTLE_NOTE:
        return ""
    if kind == "during_cs_ev" and len(idx) == 2 and idx[1] == 0:
        return _cs_value([_during(effs, idx[0], 0, se)], 0, 0, cs, se)
    if kind in CS_FIELD and len(idx) == 2:
        return _cs_value(effs, idx[0], idx[1], cs, se, CS_FIELD[kind]) + ("%" if kind == "cs_run_pct" else "")
    if kind.startswith("during_"):
        if len(idx) != 2:
            raise Unresolved(full)
        e, kind = _during(effs, idx[0], idx[1], se), kind[len("during_"):]
    elif len(idx) == 1 and (kind in FIELD or kind in ATTR):
        e = _eff(effs, idx[0])
    else:
        raise Unresolved(full)
    if kind in ATTR:
        return _attr_pct(e, ATTR[kind])
    if kind not in FIELD:
        raise Unresolved(full)
    field, pct = FIELD[kind]
    return _num(e.get(field)) + ("%" if pct == "always" else _pct(e) if pct == "coeff" else "")


def _cal(expr):
    if re.fullmatch(r"\d+(?:\.\d+)?%(?: *[+-] *\d+(?:\.\d+)?%)+", expr):  # a sum of percentages
        return _cal(expr.replace("%", "")) + "%"
    if not re.fullmatch(r"[0-9+\-*/(). ]+", expr):
        raise Unresolved("{cal}" + expr)
    try:
        v = eval(expr, {"__builtins__": {}})  # digits and operators only, checked above
    except (SyntaxError, ZeroDivisionError):
        raise Unresolved("{cal}" + expr)
    return _num(v)


def _talent(tag, talent_name):
    name = talent_name(tag)
    m = re.fullmatch(r"(TALENT_(?:EXHAUST|RECALL))_(\d+)", tag)
    if name is None and m:
        tpl = talent_name(m.group(1) + "_N")
        if tpl and len(re.findall(r"#[a-z_]+_count#", tpl)) == 1:
            name = re.sub(r"#[a-z_]+_count#", m.group(2), tpl)
    return name


def render(card, text, se, cs, tooltip_title, talent_name, parent=None, assigned=None):
    """The card's text in one language: `text` maps text keys to strings of that language;
    `tooltip_title(id)` and `talent_name(id)` give labels in it; `se` holds the skill effects of
    cards and of statuses. `assigned` is the page language's words for the assigned combatant,
    or None. An Epiphany
    variant whose `desc` is `none` shows the text of the card it varies (`parent`) with its own
    values, if its effects are of the same kinds. The text the game shows outside battle
    (`desc_outgame`) comes before the battle text (`desc`). Returns lines."""
    raw = source = None
    for c in (card, parent or {}):
        for field in ("desc_outgame", "desc"):
            key = c.get(field)
            if raw is None and key and key != "none" and key in text:
                raw, source = text[key], c
    if raw is None:
        raise Unresolved(f"no text {card.get('desc')}")
    effs = _effects(card, se)
    if source is not card and [e and e.get("eff") for e in effs] != [e and e.get("eff") for e in _effects(source, se)]:
        raise Unresolved("variant effects differ from the text's card")
    raw = re.sub(r"\$([^$#]+)#\d+\$", r"$\1$", raw)  # $Morale#1$: a keyword's variant
    # Anchor Shot's parenthesized counter tracks activations in battle only.
    raw = re.sub(r"[(（]<cc>#cs_tv_cs01_0611#</>[)）]", "", raw)
    if assigned and assigned[0].isascii():  # "of#match_comb_char#'s": the client's outside text has "of the"
        raw = re.sub(r"(?<=[A-Za-z])(?=#(?:match_comb_char|own_char)#)", " ", raw)
    if re.search(r"\{cal\}[^{]*#condition_(?:count_)?value_stack_", raw):
        raise Unresolved("running count in a sum")
    raw = re.sub(r"\{cal\}(.*?)\{/\}", lambda m: "{cal}" + re.sub(r"#cs_tv_(?!max_)\w+#", "0", m.group(1)) + "{/}", raw)
    raw = re.sub(r"#skill_eff_ev_(\w+)#", lambda m: _num((se.get(m.group(1)) or {}).get("eff_value")), raw)
    s = re.sub(r"#([a-z_]+?\d*(?:_\d+)*)#", lambda m: _fill(m, effs, cs, se, assigned), raw)
    s = re.sub(r"\{cal\}(.*?)\{/\}", lambda m: _cal(m.group(1)), s)
    if "#" in s or "{cal}" in s:
        raise Unresolved("left: " + s)

    def trig(m):
        if m.group(1).startswith("card@"):
            t = text.get("card@name@" + m.group(1)[5:])
        else:
            t = tooltip_title(m.group(1))
        if t is None:
            raise Unresolved("trigger " + m.group(1))
        return t
    s = re.sub(r"\^([A-Za-z0-9_@]+)\^", trig, s)
    s = re.sub(r"\$([^$]+)\$", r"\1", s)
    s = re.sub(r"</?(?:cc|u|i|rc|color[^>]*)>|</>", "", s)
    s = re.sub(r"\[/?(?:fc|nfc|cfc)\]|\[/\]", "", s)
    lines = [re.sub(r" {2,}", " ", ln).strip() for ln in s.split("<br>")]
    tags = [t for t in card.get("talent", "[]").strip("[]").split(",") if t and t != "TALENT_NONE"]
    if tags:
        names = [_talent(t, talent_name) for t in tags]
        if None in names:
            raise Unresolved(f"talent {tags}")
        lines.insert(0, " ".join(f"[{n}]" for n in names))
    if any(re.search(r"[#^${}\[\]<>]", ln) for ln in lines[1 if tags else 0:]):
        raise Unresolved("markup left: " + " | ".join(lines))
    return lines
