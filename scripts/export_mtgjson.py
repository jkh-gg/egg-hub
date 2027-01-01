import json
import os
import re
import uuid
from datetime import date
from typing import Any

import print_cockatrice_file
import utils

LAYOUT_MAP = {
    "double": "transform",
    "transform": "transform",
    "modal": "modal_dfc",
    "dfc": "modal_dfc",
    "flip": "flip",
    "split": "split",
    "adventure": "adventure",
    "aftermath": "aftermath",
    "battle": "battle",
    "leveler": "leveler",
}


def _detect_layout(card: dict[str, Any], face_type: str, face_text: str) -> str:
    shape = (card.get("shape") or "").lower()
    for token, layout in LAYOUT_MAP.items():
        if token in shape:
            return layout
    if "Mutate" in face_text:
        return "mutate"
    if "Saga" in face_type:
        return "saga"
    return "normal"


def _strip_italic_tags(text: str) -> str:
    return re.sub(r"\[/?i\]", "", text or "").strip()


def _parse_colors(color_str: str) -> list[str]:
    if not color_str:
        return []
    return [ch for ch in color_str.upper() if ch in {"W", "U", "B", "R", "G"}]


def _split_pt(pt_value: str) -> tuple[str | None, str | None]:
    if not pt_value or "/" not in pt_value:
        return None, None
    power, toughness = pt_value.split("/", 1)
    return power.strip(), toughness.strip()


def _printing_face_uuid(
    set_code: str, card: dict[str, Any], idx: int, side: str
) -> str:
    seed = (
        f"egg-hub-mtgjson:{set_code}:{card.get('number', idx)}:"
        f"{card.get('position', idx)}:{card.get('card_name', '')}:{side}"
    )
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, seed))


def _build_face_record(
    *,
    code: str,
    raw: dict[str, Any],
    card: dict[str, Any],
    idx: int,
    identity_meta: dict[str, Any],
    side: str,
    is_back: bool,
    uuid_self: str,
    other_face_ids: list[str],
) -> dict[str, Any]:
    suffix = "2" if is_back else ""
    image_ext = card.get("image_type") or raw.get("image_type") or "jpg"
    pos = str(card.get("position", card.get("number", idx)))

    card_for_url = {
        **card,
        "set": code,
        "shape": card.get("shape") or "normal",
        "image_type": image_ext,
    }
    pic_url = utils.get_picurl(raw, card_for_url, back=is_back)

    face_name = (card.get(f"card_name{suffix}") or card.get("card_name") or "").strip()
    full_name = (
        f"{card.get('card_name', '').strip()} // {card.get('card_name2', '').strip()}"
        if card.get("card_name2")
        else face_name
    )

    mana_cost = card.get(f"cost{suffix}", "")
    card_type = card.get(f"type{suffix}", "")
    rules_text = _strip_italic_tags(card.get(f"rules_text{suffix}", ""))
    flavor_text = _strip_italic_tags(card.get(f"flavor_text{suffix}", ""))
    layout = _detect_layout(card, card_type, rules_text)

    face_uuid = (
        identity_meta.get("back_face_uuid")
        if is_back
        else identity_meta.get("front_face_uuid")
    )

    record: dict[str, Any] = {
        "uuid": uuid_self,
        "name": full_name,
        "faceName": face_name,
        "side": side,
        "layout": layout,
        "manaCost": mana_cost,
        "manaValue": float(print_cockatrice_file.cost_to_cmc(mana_cost)),
        "colors": _parse_colors(card.get(f"color{suffix}", card.get("color", ""))),
        "colorIdentity": _parse_colors(card.get("color_identity", "")),
        "type": card_type,
        "text": rules_text,
        "flavorText": flavor_text,
        "artist": card.get("artist", ""),
        "number": str(card.get("number", "")),
        "rarity": (card.get("rarity") or "").lower(),
        "setCode": code,
        "identifiers": {
            "eggHubCardUuid": identity_meta.get("card_uuid", ""),
            "eggHubFaceUuid": face_uuid or "",
            "eggHubPosition": pos,
            "eggHubImageUrl": pic_url,
        },
    }

    if other_face_ids:
        record["otherFaceIds"] = other_face_ids

    power, toughness = _split_pt(card.get(f"pt{suffix}", ""))
    if power is not None and toughness is not None:
        record["power"] = power
        record["toughness"] = toughness

    loyalty = card.get(f"loyalty{suffix}", "")
    if loyalty:
        record["loyalty"] = str(loyalty)

    return record


def build_all_printings(
    set_payloads: list[tuple[str, dict[str, Any]]],
    printing_identity_map: dict[tuple[str, int], dict[str, Any]],
    output_path: str = "AllPrintings.json",
) -> dict[str, Any]:
    data: dict[str, Any] = {}
    today = date.today().isoformat()

    for code, raw in set_payloads:
        if raw.get("hidden"):
            continue

        set_cards: list[dict[str, Any]] = []
        for idx, card in enumerate(raw.get("cards", [])):
            identity_meta = printing_identity_map.get((code, idx), {})
            has_second_face = bool((card.get("card_name2") or "").strip())
            shape_lower = (card.get("shape") or "").lower()
            is_double_shape = "double" in shape_lower or "transform" in shape_lower

            front_uuid = _printing_face_uuid(code, card, idx, "a")
            if has_second_face:
                back_uuid = _printing_face_uuid(code, card, idx, "b")
                set_cards.append(
                    _build_face_record(
                        code=code,
                        raw=raw,
                        card=card,
                        idx=idx,
                        identity_meta=identity_meta,
                        side="a",
                        is_back=False,
                        uuid_self=front_uuid,
                        other_face_ids=[back_uuid],
                    )
                )
                set_cards.append(
                    _build_face_record(
                        code=code,
                        raw=raw,
                        card=card,
                        idx=idx,
                        identity_meta=identity_meta,
                        side="b",
                        is_back=is_double_shape,
                        uuid_self=back_uuid,
                        other_face_ids=[front_uuid],
                    )
                )
            else:
                set_cards.append(
                    _build_face_record(
                        code=code,
                        raw=raw,
                        card=card,
                        idx=idx,
                        identity_meta=identity_meta,
                        side="a",
                        is_back=False,
                        uuid_self=front_uuid,
                        other_face_ids=[],
                    )
                )

        data[code] = {
            "code": code,
            "name": raw.get("name", code),
            "releaseDate": today,
            "type": "custom",
            "baseSetSize": len(raw.get("cards", [])),
            "totalSetSize": len(set_cards),
            "cards": set_cards,
        }

    payload = {
        "meta": {
            "date": today,
            "version": "5.2.0-egg-hub",
        },
        "data": data,
    }

    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    return payload
