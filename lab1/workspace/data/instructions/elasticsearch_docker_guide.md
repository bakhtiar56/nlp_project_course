# Guide: running Elasticsearch locally with Docker

## Start a single node
    docker compose up -d
    curl http://localhost:9200/_cluster/health
Security is disabled in the teaching setup; never expose port 9200 publicly.

## Create an index
Indexes are created on first write by our MCP server with an explicit mapping
(keyword fields for ids and paths, english text fields for excerpts).

## Useful commands
- List indexes: `curl localhost:9200/_cat/indices?v`
- Count documents: `curl localhost:9200/lab1-excerpts/_count`
- Delete the teaching index: `curl -X DELETE localhost:9200/lab1-excerpts`

## Memory
Set ES_JAVA_OPTS=-Xms512m -Xmx512m on laptops with 8 GB RAM.
