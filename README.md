# TP2 à TP4 · Multiprocessing, JSON et C++

## TP2 · Répartir des calculs entre plusieurs processus

Le gestionnaire héberge la file des tâches et la file des résultats. Le Boss envoie
dix tâches. Deux Minions se partagent les calculs et résolvent chacun des systèmes
linéaires `a @ x = b`. Le Boss vérifie chaque solution reçue avec NumPy. Un résultat
incorrect ou un identifiant inattendu provoque une sortie en erreur.

Depuis la racine du dépôt, lance une commande par terminal, dans cet ordre.

| Terminal | Commande |
| --- | --- |
| Gestionnaire | `uv run ./src/tp_multithreading/manager.py` |
| Minion 1 | `uv run ./src/tp_multithreading/minion.py` |
| Minion 2 | `uv run ./src/tp_multithreading/minion.py` |
| Boss | `uv run ./src/tp_multithreading/boss.py` |

Les Minions s’arrêtent une fois la file traitée. Arrête le gestionnaire avec
`Ctrl+C` après la fin du Boss.

## TP3 · Sérialiser une tâche en JSON

`Task.to_json()` convertit une tâche en chaîne JSON. `Task.from_json(text)`
reconstruit la tâche et ses tableaux NumPy. Le test d’aller-retour vérifie
que la tâche reconstruite est égale à l’originale.

Depuis la racine du dépôt, lance les tests des deux TP.

```bash
uv run python -m unittest discover -s src
```

## TP4 · Relier le Boss Python au Minion C++ via HTTP

J’ai lancé le gestionnaire, le proxy HTTP, le Minion C++ et le Boss. Le Minion
a récupéré les tâches en JSON, les a résolues avec Eigen et a renvoyé les résultats
au Boss via le proxy et le gestionnaire. J’ai vérifié que le Boss acceptait les
10 solutions. Le plus grand résidu relatif affiché par le Minion était de
`2,45 × 10⁻¹²`, sous le seuil de `10⁻⁸`.

### Étude des performances

J’ai lancé le benchmark dans ma machine virtuelle Ubuntu avec
`./build-tp4/low_level --benchmark`. Pour chaque combinaison, j’ai relevé le
temps médian de cinq résolutions après un calcul d’échauffement. Les temps
ci-dessous couvrent la résolution numérique seule.

| Taille | Méthode | 1 thread (ms) | 2 threads (ms) | 4 threads (ms) |
|---:|:---|---:|---:|---:|
| 128 | LU | 0,111 | 0,098 | 0,663 |
| 128 | QR | 0,250 | 0,244 | 0,245 |
| 512 | LU | 5,176 | 3,520 | 3,233 |
| 512 | QR | 12,181 | 12,147 | 12,130 |
| 1024 | LU | 37,191 | 23,653 | 17,253 |
| 1024 | QR | 112,722 | 109,162 | 110,300 |
| 2048 | LU | 287,211 | 177,224 | 124,014 |
| 2048 | QR | 1 458,830 | 1 464,280 | 1 658,800 |

- J’ai remarqué que LU était plus rapide que QR sur toutes les configurations
  mesurées. Avec 4 threads, LU est environ 1,60 fois plus rapide qu’avec un seul
  thread à la taille 512, 2,16 fois à la taille 1024 et 2,32 fois à la taille 2048.
- À la taille 128, j’ai remarqué que LU ralentissait avec 4 threads. Sur un calcul
  aussi court, le coût de la parallélisation peut dépasser le gain.
- Pour QR, j’ai observé peu de variation jusqu’à la taille 1024. À la taille 2048,
  le temps médian est passé de 1,46 s avec 1 thread à 1,66 s avec 4 threads.
- J’ai relevé un résidu relatif maximal d’environ `2,22 × 10⁻¹⁵` sur l’ensemble
  du benchmark. Les deux méthodes ont donné des solutions précises sur les
  matrices testées.

## Exercice Django · Consulter des données en JSON

Le projet `exercice_django` contient deux modèles, `Station` et `Velo`. Chaque vélo est rattaché à une station. Une `DetailView` récupère l’objet demandé par sa clé primaire, puis `JsonResponse` convertit le dictionnaire produit par le modèle en réponse HTTP JSON.

| Route | Contenu |
| --- | --- |
| `/stations/<pk>/` | Champs de la station |
| `/velos/<pk>/` | Champs du vélo et identifiant de sa station |
| `/api/<pk>` | Champs du vélo avec l’objet station imbriqué, pour le client C++ |

`json()` produit les champs simples. `json_extended()` inclut aussi les relations. Pour un vélo, il inclut sa station. Pour une station, il inclut la liste de ses vélos.

### Démarrer Django et vérifier les routes

Depuis la racine du dépôt, crée les tables SQLite et ajoute un exemple :

```powershell
cd .\exercice_django
python -m pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py shell -c "from high_level.models import Station, Velo; s = Station.objects.create(nom='Centre'); v = Velo.objects.create(nom='Velo de ville', couleur='bleu', station=s); print(s.pk, v.pk)"
python manage.py runserver
```

Dans un autre terminal, remplace `1` par les identifiants affichés pour la station et le vélo :

```powershell
curl.exe -i http://127.0.0.1:8000/stations/1/
curl.exe -i http://127.0.0.1:8000/velos/1/
curl.exe -i http://127.0.0.1:8000/api/1
```

La route `/api/1` doit répondre avec `200 OK`, `Content-Type: application/json` et un objet `station` contenant son identifiant et son nom.
