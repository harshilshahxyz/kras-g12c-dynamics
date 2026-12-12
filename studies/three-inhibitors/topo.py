import shlex


def atoms(path):
    with open(path) as f:
        next(l for l in f if l.strip().startswith("m_atom["))
        fields = ["index"]
        for l in f:
            if ":::" in l:
                break
            if not l.strip().startswith("#"):
                fields.append(l.strip())
        for l in f:
            if ":::" in l:
                break
            if '"A"' not in l and int(l.split()[0]) > 4000:
                break
            row = dict(zip(fields, shlex.split(l)))
            yield row
