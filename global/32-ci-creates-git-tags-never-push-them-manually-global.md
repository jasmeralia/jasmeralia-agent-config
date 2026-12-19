## CI creates git tags

On repos where CI creates version tags on master merge, do not create or push tags
manually unless Morgan specifically requests it. Manual tags can conflict with CI's tag
creation.
