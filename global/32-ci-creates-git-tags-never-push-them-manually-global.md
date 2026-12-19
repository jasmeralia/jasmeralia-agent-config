## CI creates git tags -- never push them manually

On repos where CI creates version tags on master merge, do not create or push tags manually. Manually pushing a tag before CI runs causes a conflict when the CI `prepare-tag` job tries to create the same tag.
