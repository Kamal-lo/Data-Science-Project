# T12 — Benchmark des modèles de langage

Le benchmark évalue quatre champs annotés dans les dossiers de consultation
(délai de remise, caution provisoire, estimation et durée d’exécution). Chaque
modèle reçoit le même texte RC, CPS et BPU et les mêmes consignes. Les
annotations restent locales et servent uniquement à la comparaison.
Le jeu de test gelé T37 est exclu.

## Corpus disponible

Le dépôt contient quatre DCE synthétiques annotés utilisables pour T12
(trois de développement et un de validation). Un cinquième est réservé à T37.
Les cinq entrées réelles contiennent des métadonnées du portail. Les documents
sources réels ne sont pas disponibles dans le dépôt. Les résultats sur le corpus
synthétique ne permettent pas de conclure sur des DCE réels ou des scans.

## Lancement depuis la racine du dépôt

```powershell
$script = 'P6_devops_infrastructure/benchmark_t12/benchmark.py'
python -B $script --inventory --output "$env:TEMP/t12-inventory.json"
python -B $script --output "$env:TEMP/t12-benchmark.json"
python -B -m unittest discover -s P6_devops_infrastructure/benchmark_t12 -v
```

Utiliser un nouveau chemin de sortie pour chaque exécution. Une exécution rend
un code de sortie 1 si au moins un cas n’a pas été noté. Le rapport reste
disponible avec les états détaillés. `--provider` permet de sélectionner un ou
plusieurs fournisseurs. `--timeout` fixe le délai d’attente d’un appel en secondes.

| Fournisseur | Modèle par défaut | Accès |
|---|---|---|
| Llama | `llama3:8b` | Ollama sur `127.0.0.1:11434` |
| Mistral | `mistral-large-latest` | `MISTRAL_API_KEY` |
| OpenAI | `gpt-4o` | `OPENAI_API_KEY` |
| Anthropic | `claude-sonnet-4-6` | `ANTHROPIC_API_KEY` |

Claude Sonnet 4.6 est proposé à la place de Claude 3.5 Sonnet, la version
historique citée dans T03. Pour une étude reproductible, sélectionner les IDs
de modèle exacts et noter leurs tarifs. Pour chaque fournisseur, définir
`T12_<FOURNISSEUR>_MODEL` et, au besoin, `T12_<FOURNISSEUR>_URL`.
Les noms de fournisseur sont `LLAMA`, `MISTRAL`, `OPENAI` et `ANTHROPIC`.
Les tarifs optionnels se règlent avec `T12_<FOURNISSEUR>_INPUT_USD_PER_MTOK`
et `T12_<FOURNISSEUR>_OUTPUT_USD_PER_MTOK`. Sans ces deux valeurs ou sans compte
de jetons fourni par l’API, le coût reste inconnu. Le coût estimé applique ces
tarifs aux jetons déclarés sans reproduire la facturation des caches ou remises.

Les résultats indiquent les empreintes des sources, les modèles demandés et
servis, les états par DCE, l’exactitude par champ sur les sorties valides,
la latence moyenne des réponses et les coûts estimés disponibles. Les sorties
invalides et les erreurs apparaissent dans les décomptes, à lire avec
l’exactitude. Le rapport ne contient ni clés ni réponses brutes.

## État de la validation

Le corpus synthétique et les quatre adaptateurs peuvent être vérifiés hors
ligne. Les tests simulent les réponses des fournisseurs pour valider le
protocole, le calcul et les erreurs. Les mesures comparatives nécessitent des
accès actifs aux modèles et un corpus annoté représentatif.
