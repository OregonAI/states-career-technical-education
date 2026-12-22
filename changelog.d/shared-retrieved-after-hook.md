type: Fixed

A re-fetch through a state's `snapshot` hook no longer keeps an old `retrieved` date when the manifest `sha256` had already been moved to the new bytes (#151). What was held is now read from the committed raw file before the hook or fetch overwrites it, and the manifest `sha256` is used only when no raw file is there. The reverse also holds: unchanged bytes leave `retrieved` alone even when the manifest `sha256` differs from them. No committed document changes.
