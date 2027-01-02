# Stop the installer from giving other repositories two check runs per push

`01MB9G5TPDFHM7YKBBBVVCMFK4` · task/triage · **open**

The check workflow that the installer writes runs on every push and on every pull request, so a commit on an open pull request is checked twice.
