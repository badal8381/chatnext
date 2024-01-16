git fetch
TARGET_BRANCH=$GITHUB_BASE_REF
git diff --name-only ${CI_COMMIT_SHA} $TARGET_BRANCH | grep '\.py'
