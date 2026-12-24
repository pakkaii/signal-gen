# show a text with numbers masked (dates like 12/01/2017 and quarter labels kept)
sed -E 's/([0-9]T[0-9]{2})/<\1>/g' "$1" | perl -pe 's/<(\dT\d\d)>|(20\d\d)|(\d{1,2} de \w+ de 20\d\d)|(\d)/ defined $1?$1: defined $2?$2: defined $3?$3:"#"/ge'
