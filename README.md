# Mouse behaviour and RDoC

A catalogue of mouse behaviours with example clips, mapped onto the RDoC matrix,
plus a page of experimental-psychology classes.

Three tabs:

- **Catalogue** - 146 behaviour names, 124 clips, with the camera view (above, below or side) marked on each.
- **RDoC matrix** - domains, constructs and subconstructs, with the behaviours that belong to each.
- **Psychology classes** - purpose (Scott 1958), kinds of learning, stages of defence (Fanselow & Lester), kinds of aggression (Moyer 1968).

## Clips and credit

Every clip hosted here is CC BY or CC0, and each card names its source and licence.
Behaviours whose videos are not free to re-host link out to the original page instead.

## Rebuilding the page

`index.html` is a single self-contained file built by `builder/site.py`:

```
cd builder
python -X utf8 site.py
```

`site.py` reads the text files beside it and writes the page; `psypage.py` builds the third tab.
