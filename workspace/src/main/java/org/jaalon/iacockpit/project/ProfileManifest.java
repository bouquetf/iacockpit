package org.jaalon.iacockpit.project;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.networknt.schema.Schema;
import com.networknt.schema.SchemaRegistry;
import com.networknt.schema.dialect.Dialects;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import org.yaml.snakeyaml.LoaderOptions;
import org.yaml.snakeyaml.Yaml;
import org.yaml.snakeyaml.constructor.SafeConstructor;

final class ProfileManifest {
    static final int LIMIT = 16384;
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final Schema SCHEMA = SchemaRegistry.withDialect(Dialects.getDraft202012())
        .getSchema(ProfileManifest.class.getResourceAsStream("/profile.schema.json"));

    private ProfileManifest() {}

    static Yaml yaml() {
        var options = new LoaderOptions();
        options.setAllowDuplicateKeys(false);
        options.setMaxAliasesForCollections(0);
        options.setNestingDepthLimit(8);
        options.setCodePointLimit(LIMIT);
        return new Yaml(new SafeConstructor(options));
    }

    static ProjectProfile.Manifest parse(byte[] data) {
        if (data.length > LIMIT) throw new IllegalArgumentException();
        try {
            Object document = yaml().load(new ByteArrayInputStream(data));
            var node = MAPPER.valueToTree(document);
            if (!SCHEMA.validate(node).isEmpty()) throw new IllegalArgumentException();
            var manifest = MAPPER.treeToValue(node, ProjectProfile.Manifest.class);
            if (manifest.proposer().id().equals(manifest.verifier().id())) throw new IllegalArgumentException();
            return manifest;
        } catch (RuntimeException | IOException invalid) {
            throw new IllegalArgumentException("Invalid profile manifest");
        }
    }
}
