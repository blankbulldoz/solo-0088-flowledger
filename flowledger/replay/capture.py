import re
from ..wire.errors import Invalid


MAX_RECORDING_BYTES = 1024 * 1024
MAX_MESSAGES = 512
SESSION = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,47}\Z')
HEX = re.compile(r'[0-9a-fA-F]+\Z')


def normalize(raw):
    if not isinstance(raw, dict) or type(raw.get('format')) is not int or raw['format'] != 1:
        raise Invalid('录制格式须为 1')
    name, messages = raw.get('name'), raw.get('messages')
    if not isinstance(name, str) or not name.strip() or len(name) > 80:
        raise Invalid('录制名称须为 1 至 80 个字符')
    if not isinstance(messages, list) or not 1 <= len(messages) <= MAX_MESSAGES:
        raise Invalid('录制须包含 1 至 512 条消息')
    normalized = []
    total = 0
    for number, message in enumerate(messages, 1):
        if not isinstance(message, dict):
            raise Invalid(f'消息 {number} 须为对象')
        session, text = message.get('session'), message.get('hex')
        if not isinstance(session, str) or not SESSION.fullmatch(session):
            raise Invalid(f'消息 {number} 的会话标识无效')
        if (not isinstance(text, str) or not 2 <= len(text) <= 131070
                or len(text) % 2 or not HEX.fullmatch(text)):
            raise Invalid(f'消息 {number} 须提供有效的十六进制字节')
        total += len(text) // 2
        if total > MAX_RECORDING_BYTES:
            raise Invalid('录制总字节数超出 1 MiB')
        normalized.append({'session': session, 'hex': text.lower()})
    return {'format': 1, 'name': name.strip(), 'messages': normalized}
