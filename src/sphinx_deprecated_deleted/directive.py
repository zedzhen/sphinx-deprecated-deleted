from typing import cast

from docutils.nodes import Node
from sphinx import addnodes
from sphinx.addnodes import versionmodified
from sphinx.domains.changeset import ChangeSetDomain, VersionChange, versionlabel_classes, versionlabels
from sphinx.locale import get_translation

from sphinx_deprecated_deleted.const import directive_name, ext_name

_ = get_translation(ext_name)

versionlabels[directive_name] = _("Deprecated since version %s, will be removed in version %s")
versionlabel_classes[directive_name] = "deprecated"


class DeprecatedRemoved(VersionChange):
    required_arguments = 2

    def run(self) -> list[Node]:
        self.arguments = [(self.arguments[0], self.arguments[1]), *self.arguments[2:]]
        nodes = super().run()
        if (type_ := self.config.deprecated_removed_type) is not None:
            cast(versionmodified, nodes[0])["type"] = type_
        return nodes


note_changeset = ChangeSetDomain.note_changeset


def _patch_note_changeset(self: ChangeSetDomain, node: addnodes.versionmodified) -> None:
    if node["type"] == directive_name:
        versions = node["version"]

        node["type"] = "deprecated"
        node["version"] = versions[0]
        note_changeset(self, node)

        node["type"] = "versionremoved"
        node["version"] = versions[1]
        note_changeset(self, node)

        node["version"] = versions
        node["type"] = directive_name
    else:
        note_changeset(self, node)


ChangeSetDomain.note_changeset = _patch_note_changeset
