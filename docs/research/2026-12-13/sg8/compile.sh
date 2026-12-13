set -eu
for a in base clean changed; do
  mkdir -p "$a/classes"
  cp -r src/main/java "$a/"
  dir="$a/java/org/apache/commons/csv"
  case $a in
    clean) sed -i '/public CSVRecord next()/,+1s/isClosed()/(isClosed())/' "$dir/CSVParser.java";;
    changed) sed -i '/public CSVRecord next()/,+1s/isClosed()/isClosed() \&\& current == null/' "$dir/CSVParser.java";;
  esac
  jdk/bin/javac -proc:none -encoding UTF-8 -classpath io.jar -d "$a/classes" "$dir"/*.java GuardReplay.java
done
