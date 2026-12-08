def describe(fields, values, context, flow):
    return {**context, 'projected': flow is not None,
            'values': [{'element': f.element, 'enterprise': f.enterprise, 'hex': v.hex()}
                       for f, v in zip(fields, values)]}
