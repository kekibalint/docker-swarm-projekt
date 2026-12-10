# Feladatkezelő – Docker Swarm projekt (Felhőszámítás)

## Az alkalmazás célja
Egyszerű, többkonténeres feladatkezelő webalkalmazás: feladatok létrehozása, listázása, késznek jelölése és törlése.
A projekt célja a konténerizáció, a Swarm-szolgáltatások közötti kommunikáció, a skálázás, a helyreállás és az internetes elérhetőség bemutatása.

## Architektúra
```
Böngésző ──HTTPS──> Cloudflare Quick Tunnel ──> localhost:8080
                                                   │
                  ┌──────────── overlay hálózat: appnet ────────────┐
                  │  frontend (nginx, 2 replika)                    │
                  │      │  /api  (név alapján: backend:5000)       │
                  │  backend (Flask+gunicorn, 2→3 replika)          │
                  │      │  (név alapján: db:5432)                  │
                  │  db (postgres:16.4, 1 replika, named volume)    │
                  └─────────────────────────────────────────────────┘
```
| Service | Szerep | Image |
|---|---|---|
| frontend | UI + HTTP belépési pont, reverse proxy | saját (nginx:1.27.2-alpine alapon) |
| backend | REST API, üzleti logika | saját (python:3.12.7-slim alapon) |
| db | tartós adattárolás | postgres:16.4 |

Csak a frontend 8080-as portja publikált. A DB jelszava Docker secretben van.

## Előfeltételek
Docker Engine, GitHub/Docker Hub fiók, `cloudflared` (a nyilvános eléréshez).

## Build és push
```bash
export GHCR_USER=felhasznalonev
docker login ghcr.io -u $GHCR_USER
docker build -t ghcr.io/$GHCR_USER/projekt-backend:1.0.0 ./backend
docker build -t ghcr.io/$GHCR_USER/projekt-frontend:1.0.0 ./frontend
docker push ghcr.io/$GHCR_USER/projekt-backend:1.0.0
docker push ghcr.io/$GHCR_USER/projekt-frontend:1.0.0
```
A `stack.yml`-ban a `FELHASZNALO` helyére írd a saját felhasználónevedet. Ha a csomagok privátak, a deploy előtt `docker login`, és `--with-registry-auth` kapcsoló kell.

## Deploy (manager node-on)
```bash
docker swarm init
echo "erős-jelszó" | docker secret create db_password -
docker stack deploy -c stack.yml projekt --with-registry-auth
docker stack services projekt
docker stack ps projekt
```
Megnyitás: http://localhost:8080

## Nyilvános elérés
```bash
cloudflared tunnel --url http://localhost:8080
```
Aktuális URL: `https://<ide-kerül>.trycloudflare.com` (ideiglenes; a bemutató után a tunnelt le kell állítani).

## Tesztelés
| Teszt | Parancs / lépés | Várt eredmény |
|---|---|---|
| Funkcionális | feladat felvétele a weben, oldalfrissítés | a feladat megmarad és listázódik |
| Skálázás | `docker service scale projekt_backend=3` majd `docker service ls` | 3/3 replika |
| Hibatűrés | `docker rm -f $(docker ps -q -f name=projekt_backend \| head -n1)` majd `docker service ps projekt_backend` | új task indul, a régi Shutdown/Failed |
| Perzisztencia | `docker service update --force projekt_db` | a feladatok megmaradnak |
| Külső elérés | tunnel URL mobilnetről | az oldal betölt |

A weboldal alján látszó „Kiszolgáló replika" érték frissítésenként változhat, ez mutatja a terheléselosztást.

## Ismert korlátozások
- Egy Swarm-node esetén node-szintű hibatűrés nem demonstrálható.
- A DB egy replika, a volume helyi (a node-hoz kötött).
- A TryCloudflare URL ideiglenes, a gépnek futnia kell a bemutató alatt.
- A `version:` kulcs a Compose-specifikációban elavult, a `docker stack deploy` mégis elfogadja.

## Takarítás
```bash
docker stack rm projekt
docker secret rm db_password
```
