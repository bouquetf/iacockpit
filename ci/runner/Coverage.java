import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import org.jacoco.core.tools.ExecFileLoader;

// Run inside the disposable runner. Count probes only for loaded production classes.
public final class Coverage {
    public static void main(String[] args) throws Exception {
        var roots = new ArrayList<Path>();
        roots.add(Path.of("build/classes/java/main"));
        try (var modules = Files.list(Path.of("."))) {
            modules.limit(256).forEach(module -> roots.add(module.resolve("build/classes/java/main")));
        }
        var loader = new ExecFileLoader();
        loader.load(new File("../java.exec"));
        long hit = 0;
        long total = 0;
        for (var entry : loader.getExecutionDataStore().getContents()) {
            String name = entry.getName();
            if (!name.matches("org/jaalon/iacockpit/[a-zA-Z0-9_$/]+")
                    || roots.stream().noneMatch(root -> Files.isRegularFile(root.resolve(name + ".class")))) {
                continue;
            }
            for (boolean probe : entry.getProbes()) {
                total++;
                if (probe) {
                    hit++;
                }
            }
        }
        System.out.println(hit + " " + total);
    }
}
