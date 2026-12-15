# Sendas plugins

The plugin marketplace for [Sendas](https://sendas.org). It works in Claude Code and Codex. Each plugin lives in its own repository, and this marketplace pins each one to a release tag.

| Plugin | Repository | Access |
| --- | --- | --- |
| `cheque` | [sendasorg/cheque](https://github.com/sendasorg/cheque) | Public |
| `sendasorg-skills` | sendasorg/skills | Members of the `sendasorg` GitHub organization |
| `impeccable` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Public. Third-party (Apache 2.0); its plugin also adds hooks that run on session start, after edits and on stop |

## Install

Claude Code:

```sh
claude plugin marketplace add sendasorg/plugins
claude plugin install cheque@sendasorg
claude plugin install sendasorg-skills@sendasorg   # members only
claude plugin install impeccable@sendasorg
```

To pin it for everyone working in a repository, add this to the repository's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "sendasorg": { "source": { "source": "github", "repo": "sendasorg/plugins" } }
  },
  "enabledPlugins": { "cheque@sendasorg": true }
}
```

Codex:

```sh
codex plugin marketplace add https://github.com/sendasorg/plugins.git
codex plugin add cheque@sendasorg
codex plugin add sendasorg-skills@sendasorg        # members only
codex plugin add impeccable@sendasorg
```

Installing the private plugin clones `sendasorg/skills` with your own git credentials. Outside the organization the clone fails, and the other plugins are unaffected.

## Releasing a plugin

A plugin's own repository tags each release (`vX.Y.Z`). To publish a release here, update that plugin's `ref` in both `.claude-plugin/marketplace.json` (Claude Code) and `.agents/plugins/marketplace.json` (Codex). Keep the two files listing the same plugins at the same refs.

A third-party plugin, such as `impeccable`, is also pinned to a commit with a `sha` next to its `ref`, since a tag in someone else's repository can be moved. When you update its `ref`, set `sha` in both files to the commit the new tag points to (`git ls-remote <url> 'refs/tags/<tag>^{}'`, or the tag itself for a lightweight tag), then review the plugin's hooks at that commit.

If you previously added `sendasorg/skills` as the `sendasorg` marketplace, re-point that marketplace here; the plugin ids stay the same:

```sh
claude plugin marketplace remove sendasorg
claude plugin marketplace add sendasorg/plugins
```
