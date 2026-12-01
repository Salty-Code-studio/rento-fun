UA="rf-map/1.0 (info@saltycodestudio.com)"
for q in "Kralendijk cruise terminal Bonaire" "Fort Oranje Kralendijk" "Lagun Bonaire" "Boca Onima Bonaire" "Spelonk Bonaire lighthouse" "Plantage Bolivia Bonaire" "Cargill salt Bonaire" "Willemstoren lighthouse Bonaire" "Pekelmeer Bonaire" "Sorobon Bonaire" "Seru Largu Bonaire" "Rincon Bonaire" "Washington Slagbaai National Park entrance" "Boka Slagbaai" "Slave huts Bonaire" "Pink Beach Bonaire" "Te Amo Beach Bonaire" "Lac Bay mangrove Bonaire" "Kaminda Lagun Bonaire" "Karpata Bonaire" "Playa Chikitu Bonaire" "Eden Beach Bonaire" "Playa Lechi Bonaire"; do
 echo "== $q"; curl -s -A "$UA" -G "https://nominatim.openstreetmap.org/search" --data-urlencode "q=$q" -d "format=json&limit=3" | python3 -I -c "
import json,sys
for r in json.load(sys.stdin): print(r['lat'],r['lon'],r['display_name'][:90])"
 sleep 1.2
done
