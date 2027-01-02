import json
import os
import re
import unicodedata
import uuid
from typing import Any

REGISTRY_PATH = os.path.join("custom", "card-identities.json")

FACE1_SHARED_FIELDS = [
    "cost",
    "type",
    "rules_text",
    "special_text",
    "pt",
    "loyalty",
    "color",
    "color_identity",
    "rules_text3",
]

FACE2_SHARED_FIELDS = [
    "card_name2",
    "cost2",
    "type2",
    "rules_text2",
    "special_text2",
    "pt2",
    "loyalty2",
    "color2",
]

# Intentionally exempt: flavor_text, flavor_text2, artist, artist2,
# number, position, rarity, set, alias, alias2, notes.

SHAPE_TO_LAYOUT_FAMILY = {
    "double": "transform",
    "transform": "transform",
    "modal": "modal_dfc",
    "dfc": "modal_dfc",
    "flip": "flip",
    "split": "split",
    "aftermath": "aftermath",
    "adventure": "adventure",
    "battle": "battle",
    "leveler": "leveler",
    "saga": "saga",
    "class": "class",
    "meld": "meld",
}


class CardIdentityConflictError(Exception):
    """Raised when two cards with the same identity key have conflicting shared data."""


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    s = unicodedata.normalize("NFKC", str(value))
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = s.replace("—", "–")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def normalize_card_name(name: str) -> str:
    return normalize_text(name).casefold()


def layout_family_from_shape(shape: str) -> str:
    s = (shape or "normal").strip().lower()
    if not s or s == "normal":
        return "normal"
    for token, family in SHAPE_TO_LAYOUT_FAMILY.items():
        if token in s:
            return family
    return s


def is_two_part_card(card: dict[str, Any]) -> bool:
    family = layout_family_from_shape(card.get("shape", ""))
    name2 = normalize_text(card.get("card_name2", ""))
    if family in {
        "transform",
        "modal_dfc",
        "flip",
        "split",
        "aftermath",
        "adventure",
        "meld",
    }:
        return bool(name2)
    return bool(name2)


def canonical_display_name(card: dict[str, Any]) -> str:
    name1 = normalize_text(card.get("card_name", ""))
    name2 = normalize_text(card.get("card_name2", ""))
    if name2 and is_two_part_card(card):
        return f"{name1} // {name2}"
    return name1


def build_identity_key(card: dict[str, Any]) -> tuple[str, str]:
    display = canonical_display_name(card)
    norm_name = normalize_card_name(display)
    family = layout_family_from_shape(card.get("shape", ""))
    shape_raw = (card.get("shape") or "").lower()
    if "token" in shape_raw:
        family = f"token:{family}"
    return (norm_name, family)


def _extract_face_snapshot(card: dict[str, Any]) -> dict[str, Any]:
    snap: dict[str, Any] = {
        "layout_family": layout_family_from_shape(card.get("shape", "")),
    }
    for field in FACE1_SHARED_FIELDS:
        snap[field] = card.get(field, "")
    if is_two_part_card(card):
        for field in FACE2_SHARED_FIELDS:
            snap[field] = card.get(field, "")
    return snap


def load_registry(path: str = REGISTRY_PATH) -> dict[str, Any]:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
            if isinstance(data, dict) and isinstance(data.get("cards"), dict):
                data.setdefault("version", 2)
                return data
    return {"version": 2, "cards": {}}


def save_registry(registry: dict[str, Any], path: str = REGISTRY_PATH) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=4, ensure_ascii=False)


def register_and_validate_sets(
    set_payloads: list[tuple[str, dict[str, Any]]],
    registry_path: str = REGISTRY_PATH,
) -> tuple[dict[str, Any], dict[tuple[str, int], dict[str, Any]]]:
    registry = load_registry(registry_path)
    cards_by_uuid: dict[str, Any] = registry["cards"]

    key_to_uuid: dict[tuple[str, str], str] = {}
    for card_uuid, entry in cards_by_uuid.items():
        key = entry.get("identity_key")
        if isinstance(key, list) and len(key) == 2:
            key_to_uuid[(key[0], key[1])] = card_uuid
        else:
            norm = entry.get("normalized_name") or normalize_card_name(
                entry.get("name", "")
            )
            fam = entry.get("layout_family") or "normal"
            if norm:
                key_to_uuid[(norm, fam)] = card_uuid

    conflicts: list[str] = []
    printing_map: dict[tuple[str, int], dict[str, Any]] = {}

    # Collect current-build snapshots per (card_uuid, set_code)
    current_set_snapshots: dict[tuple[str, str], tuple[str, dict[str, Any]]] = {}

    for set_code, raw in set_payloads:
        if raw.get("hidden"):
            continue
        for idx, card in enumerate(raw.get("cards", [])):
            raw_name = normalize_text(card.get("card_name", ""))
            if not raw_name:
                continue

            display_name = canonical_display_name(card)
            id_key = build_identity_key(card)
            snapshot = _extract_face_snapshot(card)
            has_back = is_two_part_card(card)

            card_uuid = key_to_uuid.get(id_key)
            if not card_uuid:
                card_uuid = str(uuid.uuid4())
                front_uuid = str(uuid.uuid4())
                back_uuid = str(uuid.uuid4()) if has_back else None
                key_to_uuid[id_key] = card_uuid

                cards_by_uuid[card_uuid] = {
                    "uuid": card_uuid,
                    "name": display_name,
                    "normalized_name": id_key[0],
                    "layout_family": id_key[1],
                    "identity_key": [id_key[0], id_key[1]],
                    "faces": {
                        "front": {"uuid": front_uuid, "name": raw_name},
                        **(
                            {
                                "back": {
                                    "uuid": back_uuid,
                                    "name": normalize_text(card.get("card_name2", "")),
                                }
                            }
                            if has_back
                            else {}
                        ),
                    },
                    "canonical": snapshot,
                    "set_snapshots": {set_code: snapshot},
                    "first_seen_set": set_code,
                    "seen_in_sets": [set_code],
                }
            else:
                entry = cards_by_uuid[card_uuid]
                faces = entry.setdefault("faces", {})
                if "front" not in faces:
                    faces["front"] = {"uuid": str(uuid.uuid4()), "name": raw_name}
                front_uuid = faces["front"]["uuid"]

                if has_back:
                    if "back" not in faces:
                        faces["back"] = {
                            "uuid": str(uuid.uuid4()),
                            "name": normalize_text(card.get("card_name2", "")),
                        }
                    back_uuid = faces["back"]["uuid"]
                else:
                    back_uuid = None

                seen = entry.setdefault("seen_in_sets", [])
                if set_code not in seen:
                    seen.append(set_code)

            current_set_snapshots[(card_uuid, set_code)] = (display_name, snapshot)
            printing_map[(set_code, idx)] = {
                "card_uuid": card_uuid,
                "front_face_uuid": front_uuid,
                "back_face_uuid": back_uuid,
                "identity_key": [id_key[0], id_key[1]],
            }

    # Compare only across different sets present in this build
    by_uuid_sets: dict[str, list[tuple[str, str, dict[str, Any]]]] = {}
    for (card_uuid, set_code), (
        display_name,
        snapshot,
    ) in current_set_snapshots.items():
        by_uuid_sets.setdefault(card_uuid, []).append(
            (set_code, display_name, snapshot)
        )

    for card_uuid, set_entries in by_uuid_sets.items():
        entry = cards_by_uuid[card_uuid]
        set_snapshots = entry.setdefault("set_snapshots", {})
        for set_code, _, snapshot in set_entries:
            set_snapshots[set_code] = snapshot

        if len(set_entries) > 1:
            base_set, display_name, base_snap = set_entries[0]
            for other_set, _, other_snap in set_entries[1:]:
                if other_set == base_set:
                    continue
                all_fields = list(FACE1_SHARED_FIELDS)
                if any(k in base_snap or k in other_snap for k in FACE2_SHARED_FIELDS):
                    all_fields.extend(FACE2_SHARED_FIELDS)
                for field in all_fields:
                    expected = base_snap.get(field, "")
                    actual = other_snap.get(field, "")
                    if normalize_text(expected) != normalize_text(actual):
                        conflicts.append(
                            f"Conflict on '{display_name}' ({entry.get('layout_family', 'normal')}) "
                            f"between set {base_set} and set {other_set}, field '{field}': "
                            f"{expected!r} vs {actual!r}"
                        )

        # Keep canonical synced to first_seen_set if present, else first seen snapshot
        first_set = entry.get("first_seen_set")
        if first_set in set_snapshots:
            entry["canonical"] = set_snapshots[first_set]
        elif set_entries:
            entry["canonical"] = set_entries[0][2]

    if conflicts:
        raise CardIdentityConflictError("\n".join(conflicts))

    save_registry(registry, registry_path)
    return registry, printing_map
