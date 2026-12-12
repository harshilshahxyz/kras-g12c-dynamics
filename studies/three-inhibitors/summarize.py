import numpy as np
from pathlib import Path
from validate import read
from collect import drugs
from analyze import write


def med(rows, k):
    return round(float(np.median([float(r[k]) for r in rows])), 3)


def summary():
    runs = read("replicas")
    p = read("persistence")
    geom = read("geometry")
    g = [r for r in geom if r["lag"] == "0"]
    refs = read("references")
    contacts = read("contacts")
    bydrug = []
    refrows = []
    cont = []
    for drug, (_, _, reps) in drugs.items():

        def sub(rows):
            return [r for r in rows if r["drug"] == drug]

        rs = sub(runs)
        windows = sub(p)
        start = [r for r in windows if int(r["start_either"])]
        for rep in reps:
            anchors = [r for r in sub(g) if r["run"] == rep]
            if not anchors:
                continue
            s = next(r for r in rs if r["run"] == rep)
            for key in ["volume_A3", "probe12_A3", "consensus_A3", "elongation"]:
                s[key] = med(anchors, key)
            for key in sorted({r["reference"] for r in refs}):
                v = [r for r in sub(refs) if r["run"] == rep and r["reference"] == key]
                refrows.append(
                    dict(
                        drug=drug,
                        run=rep,
                        reference=key,
                        **{k: med(v, k) for k in ["core_A", "I_A", "II_A"]}
                    )
                )
            for num in range(2, 166):
                aa = next((r["aa"] for r in contacts if int(r["residue"]) == num), None)
                if not aa:
                    continue
                rows = [
                    r
                    for r in sub(contacts)
                    if int(r["residue"]) == num and r["run"] == rep
                ]
                cont.append(
                    dict(
                        drug=drug,
                        run=rep,
                        residue=num,
                        aa=aa,
                        n4=sum(int(r["within4"]) for r in rows),
                        n45=sum(int(r["within45"]) for r in rows),
                        n5=len(rows),
                    )
                )
        total = {
            key: sum(int(r[key]) for r in rs)
            for key in ["all_I_changed", "all_II_changed", "all_either", "core_either"]
        }
        total.update(
            above_control=sum(
                float(r["all_either"]) > float(r["control_median"]) for r in rs
            ),
            start=len(start),
            any15=sum(r["first_agreement_lag"] == "" for r in start),
            triplet1=sum(r["first_triplet_change_lag"] != "1" for r in start),
            triplet15=sum(r["first_triplet_change_lag"] == "" for r in start),
            end=sum(int(r["end_either"]) for r in start),
        )
        total.update(
            {
                k: med(rs, k)
                for k in ["volume_A3", "probe12_A3", "consensus_A3", "elongation"]
            }
        )
        total.update(
            {"group" + k: sum(r["group_main3"] == k for r in sub(g)) for k in "123"}
        )
        bydrug.append(dict(drug=drug, **total))
    write("summary", bydrug)
    write("run_stats", runs)
    write("reference_medians", refrows)
    write("contact_counts", cont)
    spread = []
    for num in sorted(set(r["residue"] for r in cont)):
        x = [r for r in cont if r["residue"] == num]
        row = dict(residue=num, aa=x[0]["aa"])
        for drug in drugs:
            for k in [4, 45, 5]:
                row[drug + str(k)] = sum(
                    r["n" + str(k)] for r in x if r["drug"] == drug
                )
        spread.append(row)
    write("contact_totals", spread)
    public = Path("../../docs/three-inhibitors")
    write(
        "switch-matches",
        [
            dict(
                drug=r["drug"],
                run=r["run"],
                switch_I=r["all_I_changed"],
                switch_II=r["all_II_changed"],
                either=r["all_either"],
                control_median=r["control_median"],
                either_core_fit=r["core_either"],
            )
            for r in runs
        ],
        public,
    )
    write(
        "switch-persistence",
        [
            dict(
                drug=r["drug"],
                run=r["run"],
                start_ns=r["time_ns"],
                started_different=r["start_either"],
                ended_different=r["end_either"],
                samples_different=r["n_disagree"],
                first_agreement=r["first_agreement_lag"],
                first_change_of_choices=r["first_triplet_change_lag"],
            )
            for r in p
        ],
        public,
    )


if __name__ == "__main__":
    summary()
