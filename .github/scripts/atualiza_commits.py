"""Soma os commits de todos os anos (públicos + privados) e grava no rodape.svg."""

import json
import os
import re
import urllib.request

USUARIO = "Orlando129"
ARQUIVO = "rodape.svg"
TOKEN = os.environ["GITHUB_TOKEN"]


def consulta(query):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {TOKEN}"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)["data"]["user"]["contributionsCollection"]


anos = consulta(
    f'{{ user(login: "{USUARIO}") {{ contributionsCollection {{ contributionYears }} }} }}'
)["contributionYears"]

total = 0
for ano in anos:
    dados = consulta(
        f'{{ user(login: "{USUARIO}") {{ contributionsCollection('
        f'from: "{ano}-01-01T00:00:00Z", to: "{ano}-12-31T23:59:59Z") '
        f"{{ totalCommitContributions restrictedContributionsCount }} }} }}"
    )
    # restrictedContributionsCount = contribuições em repositórios privados
    total += dados["totalCommitContributions"] + dados["restrictedContributionsCount"]

with open(ARQUIVO, encoding="utf-8") as f:
    svg = f.read()

svg = re.sub(r'(id="commits">)\d+(<)', rf"\g<1>{total}\g<2>", svg)

with open(ARQUIVO, "w", encoding="utf-8") as f:
    f.write(svg)

print(f"Total de commits: {total}")
