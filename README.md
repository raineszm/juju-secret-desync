# Reproducer

This repo show how to reproduce a state where a secret has
been deleted from an external provider but not juju's internal
database, and how that can break a charm.

## k8s

For the k8s backend, the issue can be reproduced by deploying the sample
charm from this repo `its-a-secret-k8s`, manually deleting a secret, and
triggering the config-changed hook.

```sh
charmcraft pack -p charms/its-a-secret-k8s/
juju bootstrap lxd secret
juju switch secret
juju add-model ck8s
juju deploy k8s --channel=1.32/stable --base="ubuntu@24.04" --constraints "mem=8G virt-type=virtual-machine"
juju wait-for application k8s
juju exec --unit k8s/leader -- sudo k8s status --wait-ready
juju exec --unit k8s/leader -- sudo k8s config|juju add-k8s ck8s --controller secret
juju add-model secret-repro-k8s ck8s
juju deploy ./its-a-secret-k8s_amd64.charm
juju wait-for application its-a-secret-k8s
k8s_secret=$(juju secrets --owner=unit-its-a-secret-k8s-0|awk 'NR==2 { print $1"-"$5; }')
echo $k8s_secret
juju exec -m ck8s --unit k8s/leader -- sudo k8s kubectl -n secret-repro-k8s delete secret $k8s_secret
juju status
juju config its-a-secret-k8s bool=true
juju status
juju debug-log --include its-a-secret-k8s
```
