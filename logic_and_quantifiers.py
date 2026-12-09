# CS1800 Project: Discrete Math in Loops & Conditionals
# Topic 1 = Circuits / Logic Gates   (how if-statements make decisions)
# Topic 2 = Predicates / Quantifiers (how loops check a whole group of data)
# Part 3 shows the two working together

from itertools import product

# Our "domain" for the quantifiers = this list of students
# Each student also has grades so we can do nested quantifiers later
students = [
    {"name": "Alex", "prerequisite": True, "hold": False,
     "gpa": 3.4, "permission": False,
     "grades": {"Math": 91, "CS": 88, "Writing": 79}},
    {"name": "Jordan", "prerequisite": True, "hold": False,
     "gpa": 2.7, "permission": True,
     "grades": {"Math": 74, "CS": 93, "Writing": 81}},
    {"name": "Sam", "prerequisite": False, "hold": False,
     "gpa": 3.8, "permission": False,
     "grades": {"Math": 95, "CS": 90, "Writing": 94}},
    {"name": "Taylor", "prerequisite": True, "hold": True,
     "gpa": 3.9, "permission": False,
     "grades": {"Math": 85, "CS": 97, "Writing": 90}},
    {"name": "Riley", "prerequisite": True, "hold": False,
     "gpa": 2.5, "permission": False,
     "grades": {"Math": 68, "CS": 72, "Writing": 91}},
]

COURSES = ["Math", "CS", "Writing"]


def section(title):
    print("\n" + "=" * 62)
    print(title)
    print("=" * 62)



# PART 1: LOGIC GATES / CIRCUITS


# [Logic gates] the basic gates, written as tiny functions 
# Python's `and`, `or`, `not` ARE these gates, we just name them so
# the circuit version of our condition is easy to see
def AND(a, b):
    return a and b

def OR(a, b):
    return a or b

def NOT(a):
    return not a

def NAND(a, b):
    return not (a and b)

def IMPLIES(p, q):
    # p -> q is the same as (NOT p) OR q
    return OR(NOT(p), q)


def truth_table(name, gate, num_inputs):
    # [Logic gates] product() gives every combo of True/False inputs,
    # which is exactly the rows of a truth table
    print(f"\n  {name}")
    for inputs in product([False, True], repeat=num_inputs):
        row = " ".join(str(int(x)) for x in inputs)
        print(f"    {row} | {int(gate(*inputs))}")


# --- [Logic gates] break a student into 4 simple propositions ---
# P = has prerequisite, H = has a hold, G = gpa >= 3.0, M = has permission
def propositions(s):
    return s["prerequisite"], s["hold"], s["gpa"] >= 3.0, s["permission"]


# Your original condition (this is a circuit but in python)
def eligible(student):
    return (
        student["prerequisite"]
        and not student["hold"]
        and (student["gpa"] >= 3.0 or student["permission"])
    )


# Same thing drawn as a circuit:  P AND (NOT H) AND (G OR M)
def eligible_circuit(P, H, G, M):
    return AND(AND(P, NOT(H)), OR(G, M))


# A messier but more intuitive version
# [Logic gates / equivalences] Distributive law + absorption simplify it
# back to P AND NOT H AND (G OR M), so the 3rd chunk is useless
def eligible_messy(P, H, G, M):
    return (P and not H and G) or (P and not H and M) or (P and not H and G and M)


# [Logic gates] NAND is "universal": you can build every gate from it
# This is how real chips are  built
def eligible_nand_only(P, H, G, M):
    not_ = lambda x: NAND(x, x)
    and_ = lambda x, y: not_(NAND(x, y))
    or_ = lambda x, y: NAND(not_(x), not_(y))
    return and_(and_(P, not_(H)), or_(G, M))


# [Logic gates / De Morgan's laws] flip the whole condition:
#   NOT(P AND NOT H AND (G OR M))
#   = (NOT P) OR H OR NOT(G OR M)
#   = (NOT P) OR H OR (NOT G AND NOT M)
def not_eligible_demorgan(P, H, G, M):
    return OR(OR(NOT(P), H), AND(NOT(G), NOT(M)))


def equivalent(f, g, n=4):
    # Two circuits are equivalent if they match on EVERY row of the truth table
    # Heads up: this is secretly a "for all" quantifier over 2^n rows (Part 3 idea!)
    return all(f(*row) == g(*row) for row in product([False, True], repeat=n))


def reasons_not_eligible(student):
    # [Logic gates] the De Morgan form tells us exactly WHY someone fails,
    # because each OR'd piece is its own reason
    P, H, G, M = propositions(student)
    reasons = []
    if NOT(P):
        reasons.append("missing prerequisite")
    if H:
        reasons.append("has a hold")
    if AND(NOT(G), NOT(M)):
        reasons.append("GPA under 3.0 and no permission")
    return reasons


def eligible_traced(s):
    # [Logic gates / short-circuiting] Python stops evaluating `and` as soon
    # as it sees False, and stops `or` as soon as it sees True
    # Putting the cheapest / most likely to fail check first saves work
    def check(label, value):
        print(f"      checking {label:<16} -> {value}")
        return value

    return (check("prerequisite", s["prerequisite"])
            and check("no hold", not s["hold"])
            and (check("gpa >= 3.0", s["gpa"] >= 3.0)
                 or check("permission", s["permission"])))


def part1():
    section("PART 1: LOGIC GATES")

    print("\nBasic gate truth tables (1 = True, 0 = False):")
    truth_table("AND", AND, 2)
    truth_table("OR", OR, 2)
    truth_table("NOT", NOT, 1)
    truth_table("P -> Q  (same as NOT P OR Q)", IMPLIES, 2)

    print("\nEligibility circuit: P AND (NOT H) AND (G OR M)")
    print("  P H G M | eligible")
    for P, H, G, M in product([False, True], repeat=4):
        out = eligible_circuit(P, H, G, M)
        print(f"  {int(P)} {int(H)} {int(G)} {int(M)} |    {int(out)}")

    # [Logic gates] proving the versions are the same by checking every row
    print("\nAre these the same circuit? (checked on all 16 rows)")
    print("  messy version   == circuit:", equivalent(eligible_messy, eligible_circuit))
    print("  NAND-only       == circuit:", equivalent(eligible_nand_only, eligible_circuit))
    print("  De Morgan       == NOT circuit:",
          equivalent(not_eligible_demorgan, lambda *r: NOT(eligible_circuit(*r))))

    print("\nRunning the circuit on real students:")
    for s in students:
        ok = eligible(s)
        # sanity check: Python version and gate version always agree
        assert ok == eligible_circuit(*propositions(s))
        if ok:
            print(f"  {s['name']:<7} qualifies")
        else:
            print(f"  {s['name']:<7} does NOT qualify ->", ", ".join(reasons_not_eligible(s)))

    print("\nShort-circuiting (watch how many checks actually run):")
    for name in ["Sam", "Alex", "Jordan"]:
        s = next(x for x in students if x["name"] == name)
        print(f"  {name}:")
        result = eligible_traced(s)
        print(f"      result = {bool(result)}")


# =====================================================================
# PART 2: PREDICATES & QUANTIFIERS
# =====================================================================

# [Predicates] a predicate is just a function that returns True/False
# for one element eligible(s) is our predicate E(s)
def has_an_A(grade):
    return grade >= 90


# [Quantifiers] FOR ALL written out as a loop
#   ∀x P(x): keep going while things are True, stop at the FIRST False
#   That first False element is a counterexample
def for_all(items, pred):
    checks = 0
    for x in items:
        checks += 1
        if not pred(x):
            return False, checks, x      # counterexample -> stop early
    return True, checks, None


# [Quantifiers] THERE EXISTS written out as a loop
#   ∃x P(x): stop at the FIRST True That element is a "witness"
def there_exists(items, pred):
    checks = 0
    for x in items:
        checks += 1
        if pred(x):
            return True, checks, x       # witness -> stop early
    return False, checks, None


def name_of(x):
    return x["name"] if x else None


def part2():
    section("PART 2: PREDICATES & QUANTIFIERS")

    # --- [Quantifiers] basic ∀ and ∃ ---
    print("\nE(s) = 's is eligible',  domain = all students")
    result, checks, cex = for_all(students, eligible)
    print(f"  ∀s E(s)?  {result}   (stopped after {checks} checks, counterexample: {name_of(cex)})")
    result, checks, wit = there_exists(students, eligible)
    print(f"  ∃s E(s)?  {result}    (stopped after {checks} check,  witness: {name_of(wit)})")

    # Python's built-ins do the exact same thing
    print("  all() agrees:", all(eligible(s) for s in students))
    print("  any() agrees:", any(eligible(s) for s in students))

    # --- [Quantifiers / negation] ---
    # ¬∀x E(x)  ≡  ∃x ¬E(x)    "not everyone qualifies" = "someone doesn't"
    # ¬∃x E(x)  ≡  ∀x ¬E(x)    "nobody qualifies" = "everyone fails"
    print("\nNegating quantifiers (De Morgan for quantifiers):")
    left = not all(eligible(s) for s in students)
    right = any(not eligible(s) for s in students)
    print(f"  ¬∀s E(s) = {left},  ∃s ¬E(s) = {right}  -> same? {left == right}")
    left = not any(eligible(s) for s in students)
    right = all(not eligible(s) for s in students)
    print(f"  ¬∃s E(s) = {left}, ∀s ¬E(s) = {right} -> same? {left == right}")

    # --- [Quantifiers] counterexamples: list ALL of them, not just the first ---
    counterexamples = [s["name"] for s in students if not eligible(s)]
    print("\nAll counterexamples to 'everyone qualifies':", counterexamples)

    # --- [Quantifiers] nested quantifiers: ORDER MATTERS ---
    print("\nNested quantifiers  (A(s, c) = 's got >= 90 in course c'):")

    # ∀s ∃c A(s,c): every student has at least one A somewhere
    q1 = all(any(has_an_A(s["grades"][c]) for c in COURSES) for s in students)
    # ∃c ∀s A(s,c): there's ONE course where everybody got an A
    q2 = any(all(has_an_A(s["grades"][c]) for s in students) for c in COURSES)
    print(f"  ∀s ∃c A(s,c)  every student has some A ............ {q1}")
    print(f"  ∃c ∀s A(s,c)  one course where everyone got an A .. {q2}")
    print("    ^ swapping ∀ and ∃ changed the answer!")

    # ∃s ∀c A(s,c): some student got straight A's
    straight_a = [s["name"] for s in students
                  if all(has_an_A(s["grades"][c]) for c in COURSES)]
    print(f"  ∃s ∀c A(s,c)  someone got straight A's ............ {bool(straight_a)} {straight_a}")

    # ∀s ∀c grade >= 70: everyone passed everything? find the counterexample pair
    passed_all = True
    for s in students:
        for c in COURSES:
            if s["grades"][c] < 70:
                passed_all = False
                print(f"  ∀s ∀c grade>=70  everyone passed everything ....... False "
                      f"(counterexample: {s['name']} in {c}, {s['grades'][c]})")
                break                  # inner loop stops early
        if not passed_all:
            break                      # and so does the outer one
    if passed_all:
        print("  ∀s ∀c grade>=70  everyone passed everything ....... True")


# =====================================================================
# PART 3: BOTH TOGETHER + COMPARISONS
# =====================================================================

def part3():
    section("PART 3: GATES + QUANTIFIERS TOGETHER")

    # --- [Both] quantifier with an implication inside ---
    # "Every student WITH permission has the prerequisite"
    #   ∀s (M(s) -> P(s))     and  ->  is a gate: NOT M OR P
    # Students without permission make the implication automatically True
    rule = all(IMPLIES(s["permission"], s["prerequisite"]) for s in students)
    print("\n∀s (Permission(s) -> Prereq(s)):", rule)

    # "Every student on hold has a high GPA" -- also an implication
    rule2 = all(IMPLIES(s["hold"], s["gpa"] >= 3.0) for s in students)
    print("∀s (Hold(s) -> GPA(s) >= 3.0):  ", rule2)

    # --- [Both] restricted quantifier + nested quantifier + gates ---
    # "Is there a course where every ELIGIBLE student got at least 85?"
    #   ∃c ∀s (E(s) -> grade(s,c) >= 85)
    print("\n∃c ∀s (E(s) -> grade(s, c) >= 85):")
    for c in COURSES:
        holds = all(IMPLIES(eligible(s), s["grades"][c] >= 85) for s in students)
        print(f"  course {c:<8} works? {holds}")

    # --- [Comparison] efficiency: early stopping vs checking everything ---
    # all(generator) stops at the first False (short-circuit, like AND gates)
    # all([list]) builds the whole list first, so EVERY student gets checked
    calls = {"n": 0}

    def counted_eligible(s):
        calls["n"] += 1
        return eligible(s)

    calls["n"] = 0
    all(counted_eligible(s) for s in students)
    lazy = calls["n"]

    calls["n"] = 0
    all([counted_eligible(s) for s in students])
    eager = calls["n"]

    print("\nEfficiency of ∀ with early stopping:")
    print(f"  all(generator) checked {lazy} students")
    print(f"  all([list])    checked {eager} students")

    # --- [Comparison] ∀ over many inputs is like one big AND gate,
    #                  ∃ over many inputs is like one big OR gate ---
    print("\n∀ is a big AND gate, ∃ is a big OR gate:")
    e = [eligible(s) for s in students]
    big_and = e[0] and e[1] and e[2] and e[3] and e[4]
    big_or = e[0] or e[1] or e[2] or e[3] or e[4]
    print(f"  E(Alex) AND E(Jordan) AND ... = {big_and}   all() = {all(e)}")
    print(f"  E(Alex) OR  E(Jordan) OR  ... = {big_or}    any() = {any(e)}")

    # --- [Quantifiers edge case] vacuous truth on an empty domain ---
    # ∀ over nothing is True (no counterexample exists)
    # ∃ over nothing is False (no witness exists)
    # Same as: an AND gate's identity is True, an OR gate's identity is False
    print("\nEmpty domain (vacuous truth):")
    print("  all([]) =", all([]), "  any([]) =", any([]))


if __name__ == "__main__":
    part1()
    part2()
    part3()
