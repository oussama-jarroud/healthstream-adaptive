#!/usr/bin/env bash
set -euo pipefail
cd "$1"
run=$(basename "$1")
base=/healthstream
input=$base/processed/recording_inventory.csv
output=$base/results/$run
export HADOOP_CONF_DIR="$HADOOP_HOME/etc/hadoop"
jps
hdfs dfsadmin -report
yarn node -list
hdfs dfs -mkdir -p "$base/raw" "$base/processed" "$output"

# Verify existing input byte for byte on reruns. Never overwrite HDFS files.
for dir in raw processed; do
  existing=$(hdfs dfs -ls -C "$base/$dir")
  missing=()
  for file in "$dir"/*; do
    if ! grep -Fxq "$base/$file" <<< "$existing"; then
      missing+=("$file")
    fi
  done
  if (( ${#missing[@]} )); then
    hdfs dfs -put "${missing[@]}" "$base/$dir/"
  fi
  mkdir -p "check/$dir"
  inputs=()
  for file in "$dir"/*; do inputs+=("$base/$file"); done
  hdfs dfs -get "${inputs[@]}" "check/$dir/"
  for file in "$dir"/*; do
    cmp "$file" "check/$file"
    echo "Verified $file"
  done
done
hdfs dfs -ls -h "$base/raw" "$base/processed"
hdfs dfs -du -h "$base/raw"
hdfs fsck "$base" -files -blocks -locations
echo "MapReduce on YARN"
time hadoop jar "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.reduces=1 -D mapreduce.map.memory.mb=512 \
  -D mapreduce.reduce.memory.mb=512 -D yarn.app.mapreduce.am.resource.mb=512 \
  -D mapreduce.map.java.opts=-Xmx256m -D mapreduce.reduce.java.opts=-Xmx256m \
  -D yarn.app.mapreduce.am.command-opts=-Xmx256m \
  -files counts.py -input "$input" -output "$output/mr" \
  -mapper "python3 counts.py map" -reducer "python3 counts.py reduce"
echo 'alarm_type,label,recordings' > mapreduce.csv
hdfs dfs -cat "$output/mr/part-*" | tr '\t' ',' >> mapreduce.csv
cat mapreduce.csv
echo "Spark local driver with HDFS input"
time spark-submit --master 'local[2]' --driver-memory 512m \
  --conf spark.sql.shuffle.partitions=2 --conf spark.ui.enabled=false \
  spark_counts.py "$input" "$output/parquet" | tee spark.txt
echo 'alarm_type,label,recordings' > spark.csv
grep '^COUNT,' spark.txt | cut -d, -f2- >> spark.csv
hdfs dfs -ls -R "$output"
