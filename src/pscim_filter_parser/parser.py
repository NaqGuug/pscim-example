import pyparsing as pp

from .filter_ast import (
    AttrExp,
    LogExp,
    NotExp,
    ValuePath,
)

# See SCIM attribute notation and filter grammar rules
# https://datatracker.ietf.org/doc/html/rfc7643#section-2.1
# https://datatracker.ietf.org/doc/html/rfc7644#section-3.4.2.2
# Important errata
# https://errata.rfc-editor.org/eid4690/
# https://errata.rfc-editor.org/eid7322/
# https://errata.rfc-editor.org/eid7319/


pp.ParserElement.enable_packrat()
pp.ParserElement.set_default_whitespace_chars("")

SP = pp.Suppress(" ")

# ATTRNAME
attr_name = pp.Word(pp.alphas, pp.alphanums+"_-$").set_parse_action(pp.pyparsing_common.downcase_tokens)

# URN
# Trailing lookahead leaves the final ":attrName" for attr_path_base to consume
urn = pp.Regex(
    r"urn:[A-Za-z0-9][A-Za-z0-9-]{0,31}:([A-Za-z0-9()+,\-.:=@;$_!*']|%[0-9A-Fa-f]{2})+(?=:)"
).set_parse_action(pp.pyparsing_common.downcase_tokens)

attr_path_base = (
    pp.Optional(urn("URN") + pp.Suppress(":"))
    + attr_name("attrName")
)

# Sub-attribute
sub_attr = pp.Combine(pp.Suppress(".") + attr_name("subAttr"))
attr_path = attr_path_base + pp.Optional(sub_attr)


# Operators
compare_op = pp.one_of(["eq", "ne", "co", "sw", "ew", "gt", "ge", "lt", "le"], caseless=True, as_keyword=True)
has_presence = pp.CaselessKeyword("pr")
AND = SP + pp.CaselessKeyword("and") + SP
OR = SP + pp.CaselessKeyword("or") + SP
# https://errata.rfc-editor.org/eid7319/
NOT = pp.CaselessKeyword("not") + pp.Optional(SP) + pp.FollowedBy("(")
LBRACK, RBRACK = pp.Suppress.using_each("[]")


# Values
value_boolean = pp.one_of(["true", "false"], as_keyword=True).set_parse_action(lambda t: t[0] == "true")
value_none = pp.Keyword("null").set_parse_action(lambda: [None])
value_number = pp.Regex(r"-?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?").set_parse_action(
    lambda t: float(t[0]) if any(s in t[0] for s in ".eE") else int(t[0])
)
value_string = pp.QuotedString('"')
comp_value = value_string | value_number | value_boolean | value_none


# Plain expressions (no nested brackets)
operators = has_presence("op") | compare_op("op") + SP + comp_value("value")
attr_exp = pp.Group(attr_path + SP + operators).set_parse_action(AttrExp.parse)

# Logical operators for plain expressions
val_filter = pp.infix_notation(
    attr_exp,
    [
        (NOT, 1, pp.OpAssoc.RIGHT, NotExp.parse),
        (AND, 2, pp.OpAssoc.LEFT,  LogExp.parse),
        (OR,  2, pp.OpAssoc.LEFT,  LogExp.parse)
    ]
)

# Value path with nested brackets
value_path = pp.Group(
    # NOTE: RFC grammar says this should be 'attrPath'
    # In relity 'subAttr' cannot be present, as they are inside the brackets.
    attr_path_base + LBRACK + val_filter("subFilter") + RBRACK
).set_parse_action(ValuePath.parse)

# Logical operators for filtering
filter_ = pp.infix_notation(
    (value_path | attr_exp),
    [
        (NOT, 1, pp.OpAssoc.RIGHT, NotExp.parse),
        (AND, 2, pp.OpAssoc.LEFT,  LogExp.parse),
        (OR,  2, pp.OpAssoc.LEFT,  LogExp.parse)
    ]
)

# Final SCIM filter parser
scim_filter = (filter_ + pp.StringEnd())("scimFilter")

# SCIM path filter for patch operations
scim_path = ((value_path | attr_path_base) + pp.Optional(sub_attr) + pp.StringEnd())("scimPath")
