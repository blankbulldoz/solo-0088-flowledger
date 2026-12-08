from dataclasses import dataclass
from .errors import Invalid


VARIABLE = 65535


@dataclass(frozen=True)
class Field:
    element: int
    size: int
    enterprise: int


def specifiers(r, count):
    result = []
    for _ in range(count):
        code, width = r.number(2), r.number(2)
        enterprise = r.number(4) if code & 32768 else 0
        if not width:
            raise Invalid('模板字段长度为零')
        if code & 32768 and not enterprise:
            raise Invalid('企业字段编号为零')
        result.append(Field(code & 32767, width, enterprise))
    return tuple(result)


def read_value(r, field):
    size = field.size
    if size == VARIABLE:
        size = r.number(1)
        if size == 255:
            size = r.number(2)
            if size < 255:
                raise Invalid('变长字段使用了无效的扩展长度')
    return r.take(size)
