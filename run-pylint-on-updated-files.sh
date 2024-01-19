git fetch
TARGET_BRANCH=$GITHUB_BASE_REF
if [ -z "$TARGET_BRANCH" ]; then
  TARGET_BRANCH=master
fi

pylint $(git diff --name-only $TARGET_BRANCH | grep '\.py')
