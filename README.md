# TP2 et TP3 · Multiprocessing et Django

## TP2 · Répartir des calculs entre plusieurs processus

Le TP met en place une architecture Boss/Minion. Le Boss crée des tâches de calcul et deux Minions les récupèrent dans une file commune. Chaque tâche résout un système linéaire `a @ x = b` avec NumPy et mesure la durée du calcul.

```text
Boss ──▶ task_queue ──▶ Minions
Boss ◀── result_queue ◀── Minions
```

- `QueueManager` héberge les deux files.
- `QueueClient` connecte le Boss et les Minions au serveur de files.
- `Boss` attribue un identifiant à chaque tâche. Le programme principal les envoie et affiche les durées reçues.
- Chaque `Minion` calcule une tâche à la fois et renvoie le résultat. Les deux Minions tournent dans des processus distincts. Chaque Minion s’arrête à la réception de `None`.
- `Task` fournit aussi `to_json()` et `from_json()`. Un test vérifie que l’aller-retour conserve les données. Les files du gestionnaire utilisent la sérialisation de `multiprocessing`.

### Lancer le TP et ses tests

Depuis la racine du dépôt, dans PowerShell :

```powershell
python -m pip install "numpy>=2.0"
$env:PYTHONPATH = "src"
python -m unittest -v tp_multithreading.test_task
```

Pour exécuter le programme, ouvre quatre terminaux dans la racine du dépôt et définis `$env:PYTHONPATH = "src"` dans chacun. Lance le serveur de files dans le premier, un Minion dans chacun des deux suivants, puis le Boss dans le dernier.

| Terminal | Commande |
| --- | --- |
| Serveur de files | `python -m tp_multithreading.queue_manager` |
| Minion 1 | `python -m tp_multithreading.Minion` |
| Minion 2 | `python -m tp_multithreading.Minion` |
| Boss | `python -m tp_multithreading.main` |

Le Boss envoie cinq tâches et affiche leur durée au fur et à mesure des retours. Une fois l’exercice terminé, arrête le serveur de files avec `Ctrl+C`.

## TP3 · Consulter des données Django en JSON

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
