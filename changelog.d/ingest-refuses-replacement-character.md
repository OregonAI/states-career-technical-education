type: Fixed

Ingest refuses any text that holds a replacement character (U+FFFD), naming the source and the place, whichever reader made it; before, only the readers that checked for one did (#116). No held document holds one.
