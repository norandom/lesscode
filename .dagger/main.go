package main

import (
	"context"
	"fmt"
	"strings"

	"dagger/lesscode-ci/internal/dagger"
)

// LesscodeCi runs the same native checks locally and in GitHub Actions.
type LesscodeCi struct{}

// Evidence exports logs and exit codes even when a correctness check fails.
// Use Check to enforce the recorded result.
func (m *LesscodeCi) Evidence(
	// +defaultPath="/"
	// +ignore=["**", "!native/**", "!model/**", "!tools/check_native.sh", "!tools/check_sg56.sh", "!tools/install_nextest.sh", "!tools/guide-optimizer/**", "!docs/experiments/annotation-driver/pack-guide-v3.md", "!.kiro/vocabulary.toml", "!.kiro/complexity-budgets.json", "!docs/research/2026-12-15/sg56/receipts.tar.xz", "!docs/research/2026-12-15/sg56/domain.rs", "!docs/examples/report-set/**", "native/target/**", "model/target/**", "tools/guide-optimizer/target/**"]
	source *dagger.Directory,
	revision string,
) *dagger.Directory {
	return dag.Container().
		From("rust:1.98.1-bookworm").
		WithExec([]string{"rustup", "component", "add", "rustfmt", "clippy"}).
		WithFile("/workspace/tools/install_nextest.sh", source.File("tools/install_nextest.sh")).
		WithExec([]string{"bash", "/workspace/tools/install_nextest.sh"}).
		WithMountedCache("/usr/local/cargo/registry", dag.CacheVolume("lesscode-cargo-registry-1.98.1")).
		WithDirectory("/workspace/native", source.Directory("native")).
		// The report's vocabulary, which the core takes in as text (spec report-set, decision D10).
		WithFile("/workspace/.kiro/vocabulary.toml", source.File(".kiro/vocabulary.toml")).
		WithFile("/workspace/.kiro/complexity-budgets.json", source.File(".kiro/complexity-budgets.json")).
		WithFile("/workspace/docs/research/2026-12-15/sg56/receipts.tar.xz", source.File("docs/research/2026-12-15/sg56/receipts.tar.xz")).
		WithFile("/workspace/docs/research/2026-12-15/sg56/domain.rs", source.File("docs/research/2026-12-15/sg56/domain.rs")).
		// The example of a report set, which the checks make again from its inputs (task 8.1).
		WithDirectory("/workspace/docs/examples/report-set", source.Directory("docs/examples/report-set")).
		// The seam: its source scan, and the guide optimiser's dependency on it.
		WithDirectory("/workspace/model", source.Directory("model")).
		WithFile("/workspace/tools/check_native.sh", source.File("tools/check_native.sh")).
		WithFile("/workspace/tools/check_sg56.sh", source.File("tools/check_sg56.sh")).
		WithDirectory("/workspace/tools/guide-optimizer", source.Directory("tools/guide-optimizer")).
		// The one document the optimiser's dry run reads.
		WithFile("/workspace/docs/experiments/annotation-driver/pack-guide-v3.md", source.File("docs/experiments/annotation-driver/pack-guide-v3.md")).
		WithMountedCache("/workspace/native/target", dag.CacheVolume("lesscode-native-target-1.98.1")).
		WithEnvVariable("GITHUB_SHA", revision).
		// Cargo decides by a file's time whether to build again. The target directory is kept
		// between runs, so a run that builds an older state of the source after a newer state was
		// saved leaves binaries that look newer than the files they lack: the next run then tests
		// them unbuilt (seen 2026-11-24, after a run that was started before an edit and stopped:
		// "Finished in 0.10s", two new tests missing from the log, overall 0). The core's own files
		// get the time of this run, so the core is built in every run; its dependencies stay built.
		WithExec([]string{"find", "/workspace/native", "-path", "/workspace/native/target", "-prune", "-o", "-type", "f", "-exec", "touch", "{}", "+"}).
		// The seam's and the guide optimiser's checks run in this job only; no other platform compiles the client library.
		// Keep both experiment targets disposable, including the full model suite.
		WithMountedTemp("/sg56").
		WithMountedTemp("/workspace/model/target").
		WithEnvVariable("CARGO_PROFILE_DEV_DEBUG", "0").
		WithEnvVariable("CARGO_PROFILE_TEST_DEBUG", "0").
		WithEnvVariable("CARGO_INCREMENTAL", "0").
		// This isolated image must be able to run the entire lane without Python.
		WithoutFile("/usr/bin/python3").
		WithoutFile("/usr/bin/python3.11").
		WithEnvVariable("LESSCODE_CHECK_SEAM", "1").
		WithEnvVariable("LESSCODE_CHECK_SG56_INSTALL", "1").
		WithWorkdir("/workspace").
		WithExec([]string{"bash", "tools/check_native.sh", "/evidence"}, dagger.ContainerWithExecOpts{Expect: dagger.ReturnTypeAny}).
		Directory("/evidence")
}

// Check fails when any native check failed. Evidence remains separately exportable.
func (m *LesscodeCi) Check(
	ctx context.Context,
	// +defaultPath="/"
	// +ignore=["**", "!native/**", "!model/**", "!tools/check_native.sh", "!tools/check_sg56.sh", "!tools/install_nextest.sh", "!tools/guide-optimizer/**", "!docs/experiments/annotation-driver/pack-guide-v3.md", "!.kiro/vocabulary.toml", "!.kiro/complexity-budgets.json", "!docs/research/2026-12-15/sg56/receipts.tar.xz", "!docs/research/2026-12-15/sg56/domain.rs", "!docs/examples/report-set/**", "native/target/**", "model/target/**", "tools/guide-optimizer/target/**"]
	source *dagger.Directory,
	revision string,
) (string, error) {
	code, err := m.Evidence(source, revision).File("overall.exit-code").Contents(ctx)
	if err != nil {
		return "", err
	}
	if strings.TrimSpace(code) != "0" {
		return "", fmt.Errorf("native checks failed; export evidence for individual logs and exit codes")
	}
	return "All native checks passed", nil
}
