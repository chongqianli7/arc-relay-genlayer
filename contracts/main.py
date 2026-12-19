# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import json
from genlayer import *

ELEMENTS = "fire water grass electric ground rock ice steel flying bug fighting poison dragon fairy normal psychic ghost dark".split()


def chart(attack: str, targets: list) -> str:
    response = gl.nondet.web.get("https://pokeapi.co/api/v2/type/" + attack)
    if response.status != 200:
        raise gl.vm.UserError("CHART_UNAVAILABLE")
    data = json.loads(response.body)
    if data["name"] != attack:
        raise gl.vm.UserError("WRONG_CHART")
    scores = []
    for target in targets:
        hits = [score for field, score in (("double_damage_to", 4), ("half_damage_to", 1), ("no_damage_to", 0))
                if target in [row["name"] for row in data["damage_relations"][field]]]
        if len(hits) > 1:
            raise gl.vm.UserError("CONFLICTING_CHART")
        scores.append(hits[0] if hits else 2)
    return json.dumps(scores)


class ArcRelay(gl.Contract):
    count: u256
    games: TreeMap[u256, str]

    def __init__(self):
        self.count = u256(0)

    @gl.public.write
    def open_round(self, first: str, second: str):
        if first not in ELEMENTS or second not in ELEMENTS or first == second:
            raise gl.vm.UserError("INVALID_PAIR")
        self.count = u256(self.count + 1)
        self.games[self.count] = json.dumps({"host": str(gl.message.sender_address).lower(),
            "targets": [first, second], "status": "OPEN", "plays": [], "winner": ""})

    @gl.public.write
    def play(self, number: u256, attack: str):
        if number not in self.games or attack not in ELEMENTS:
            raise gl.vm.UserError("INVALID_PLAY")
        game = json.loads(self.games[number])
        actor = str(gl.message.sender_address).lower()
        if game["status"] != "OPEN":
            raise gl.vm.UserError("ROUND_CLOSED")
        if actor == game["host"]:
            raise gl.vm.UserError("HOST_CANNOT_PLAY")
        if any(play["attack"] == attack for play in game["plays"]):
            raise gl.vm.UserError("ELEMENT_USED")
        def inspect() -> str:
            return chart(attack, game["targets"])
        scores = json.loads(gl.eq_principle.strict_eq(inspect))
        game["plays"].append({"player": actor, "attack": attack, "half_units": scores})
        if scores == [4, 4]:
            game.update(status="SOLVED", winner=actor)
        elif len(game["plays"]) == len(ELEMENTS):
            game["status"] = "EXHAUSTED"
        self.games[number] = json.dumps(game)

    @gl.public.view
    def record(self, number: u256) -> str:
        return self.games.get(number, "")

    @gl.public.view
    def total(self) -> u256:
        return self.count
