# PDF-dokumentáció vázlata (2–4 oldal)
Ezt töltsd ki a saját képernyőképeiddel/parancskimeneteiddel, majd exportáld PDF-be (pl. Word/Google Docs vagy pandoc).

1. **Bevezetés**: az app célja (1–2 mondat), használt technológiák
2. **Architektúra**: ábra (a README-ből), a három service szerepe, hálózat, volume, secret
3. **Telepítés**: Dockerfile-ok rövid magyarázata (rögzített verziók, nem root user), image push, `docker stack deploy`
   - 📸 `docker stack services projekt`, `docker stack ps projekt`
4. **Tesztek eredményei** (mindegyikhez kimenet/képernyőkép)
   - Funkcionális: feladat felvétele a böngészőben
   - Skálázás: `docker service scale projekt_backend=3` + `docker service ls`
   - Hibatűrés: `docker rm -f ...` + `docker service ps projekt_backend`
   - Perzisztencia: `docker service update --force projekt_db` előtt/után
   - Külső elérés: a trycloudflare URL mobilról
5. **Biztonság**: Docker secret, csak a 8080-as port publikált, nincs jelszó a repóban
6. **Ismert korlátok**: lásd README
7. **Linkek**: GitHub repo, nyilvános URL
