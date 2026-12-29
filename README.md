# gitops-platform

Desired state of the tools the platform team runs. Argo CD syncs this repo, so a
merge to `main` is a deployment.

| Path | Contents |
|---|---|
| `clusters/<cluster>/<tool>.yaml` | Which tools a cluster runs, and their chart versions |
| `platform/<tool>/values.yaml` | Settings shared by every cluster |
| `platform/<tool>/values-<cluster>.yaml` | What differs on one cluster. Optional |

Clusters are created in `infra-live`. The `gitops` repo holds the product
applications, and `bootstrap/gitops-platform.yaml` there tells Argo CD to read
this repo.

| To | Change |
|---|---|
| Add a tool | Add both `clusters/<cluster>/<tool>.yaml` and `platform/<tool>/values.yaml` |
| Upgrade a tool | `version` in `clusters/<cluster>/<tool>.yaml` |
| Change a setting | `platform/<tool>/values.yaml` |
| Remove a tool | Delete `clusters/<cluster>/<tool>.yaml` |

`platform-dev` is where tools and new versions are tried first.

Check a change before opening a pull request (needs Helm and uv):

```bash
uv run scripts/render.py   # writes the manifests to .rendered/
```
