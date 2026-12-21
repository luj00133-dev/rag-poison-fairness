import io
p='paper/manuscript_B_TDSC_submission.md'
s=io.open(p,encoding='utf-8').read()

def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:90])
    s=s.replace(old,new)

rep("Our work does not propose a new attack; it asks whether the defenses proposed against these attacks hold under adaptation.",
    "Our work builds on these poisoning attacks and asks whether the defenses proposed against them hold against an attacker that knows the defense.")
rep("We show it is structural.", "We test this claim directly with two defense-aware attacks.")
rep("Retrieval-specific adaptive evaluation exists for factual poisoning [17, 18] but not, to our knowledge, for fairness-targeted poisoning or for the fairness-defense family. This paper fills that gap, and shows that the gap matters: the conclusion changes, and not only in magnitude.",
    "Retrieval-specific adaptive evaluation has been studied for factual poisoning [17, 18]. We are not aware of a systematic evaluation of fairness-targeted poisoning defenses under a defense-aware attacker; this paper studies three representative defenses in that setting.")
rep("This is the part of the original \"randomization is not a defense against knowledge\" argument that is valid.",
    "This is the valid part of the argument that randomization is not a defense against knowledge.")
rep("## 4. What Public Randomization Does and Does Not Buy", "## 4. What Public Randomization Can and Cannot Buy")
rep("So \"attack the expectation\" is not, by itself, a stronger attack here; the strength sweep is what defeats the mechanism.",
    "So attacking the expectation is not by itself a stronger attack here; the strength sweep is what defeats the mechanism.")
s=s.replace('threat modelling','threat modeling').replace('labelled','labeled').replace('modelling','modeling')
io.open(p,'w',encoding='utf-8',newline='\n').write(s)
print('polish edits applied')

