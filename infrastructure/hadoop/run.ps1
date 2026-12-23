$ErrorActionPreference = "Stop"
$run = "healthstream-" + [guid]::NewGuid().ToString("N")
$stage = "data/processed/$run"
$remote = "/tmp/$run"
function Invoke-CheckedDocker {
    docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker operation failed: $args" }
}

& {
    .venv\Scripts\python -m src.processing.batch --stage $stage
    if ($LASTEXITCODE) { throw "Check the local inventory" }
    Copy-Item src/processing/counts.py,src/processing/spark_counts.py,infrastructure/hadoop/run.sh $stage
    Invoke-CheckedDocker cp $stage "hadoop-master:$remote"
    foreach ($node in "hadoop-slave1","hadoop-slave2") {
        Invoke-CheckedDocker exec $node bash -c 'jps && python3 --version'
    }
    Invoke-CheckedDocker exec hadoop-master bash "$remote/run.sh" $remote
    foreach ($engine in "mapreduce","spark") {
        Invoke-CheckedDocker cp "hadoop-master:$remote/$engine.csv" "results/$engine.csv"
    }
    .venv\Scripts\python -m src.processing.batch
    if ($LASTEXITCODE) { throw "Counts differ" }
} 2>&1 | Tee-Object -FilePath results/batch.txt
