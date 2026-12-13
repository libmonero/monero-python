---
title: Scripts
---
# Scripts

The folder {{ source("bin") }} has the scripts that build, test and check the repository. CI, VS Code and the packages run them, and
so can you. The scripts of the checks install the versions of their tools that CI has, in `.cache`, so what fails in CI fails on your
machine too.

The first lines of each script say what it does and how it is run, with its arguments and its variables. The tables below are made from
those files: the **Used by** column is not written by hand, it is what the workflows, the tasks of VS Code, the packages and the other
scripts call, and a script that nothing calls is run by hand. The examples of the docs run them from the root of the repository.

{% for group in script_groups -%}
## {{ group.title }}

{{ group.intro }}

| Script | What it does | Takes | Used by |
| --- | --- | --- | --- |
{% for row in group.rows -%}
| {{ source(row.path) }} | {{ row.what }} | {{ row.takes if row.takes else "none" }} | {{ row.used_by if row.used_by else "by hand" }} |
{% endfor %}
{% endfor -%}

## The packages have scripts too

The scripts of the deb and rpm packages are in {{ source("debian") }} and {{ source("rpm") }}, with the files of each package, and not
here: [Packages](packages.md) has them.

## A new script

1. Put it in `bin/`, with a first comment that says what it does, how it is run, and the variables that it reads, as the others do.
2. Start it with `#!/usr/bin/env bash` and `set -euo pipefail`. A script that the packages run is plain `sh` and starts with
   `set -eu`, as {{ source("bin/install_static_deps.sh") }}, {{ source("bin/retry.sh") }} and
   {{ source("bin/linux32_if_needed.sh") }} do.
3. Add its row to {{ source("docs/mkdocs/scripts.yml") }}. The build of the docs fails until every file of `bin/` has one, and when
   a row has a variable that its script does not read.
4. If CI runs it, add it as a step of the workflow. If a developer runs it often, add a task for it to
   {{ source(".vscode/tasks.json") }} ([VS Code](../tests/vscode/index.md)).
