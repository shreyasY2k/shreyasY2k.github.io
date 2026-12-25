"""Builds every résumé from one source, resume/Shreyas-Kaushik.tex (the facts live only there).

  python3 resume/build.py      writes resume/variants/<Role>.tex and the PDFs (needs tectonic):
    Shreyas-Kaushik.pdf                    the default, linked from the site: the Forward Deployed Engineer version
    cv/shreyas-kaushik-<role>.pdf          the others, shared by direct link only (not linked, not in the sitemap, noindex)
"""
import re, pathlib, sys
R = pathlib.Path(__file__).resolve().parent
base = (R / "Shreyas-Kaushik.tex").read_text()
m = re.search(r"\\section\{Summary\}\n\\small\{\n(.*?)\n\}", base, re.S)
assert m, "summary"
def skills_block(order):
    sk = re.search(r"(\\section\{Technical Skills\}\n  \\resumeSubHeadingListStart\n)(.*?)(  \\resumeSubHeadingListEnd)", base, re.S)
    lines = {re.search(r"\\resumeSubItem\{([^}]*)\}", l).group(1): l for l in sk.group(2).strip("\n").split("\n")}
    return sk, "\n".join(lines[k] if k in lines else k for k in order) + "\n"
FRONT = r"    \resumeSubItem{Frontend}{React, TypeScript, Vite, Tailwind CSS, Material UI, accessible design systems, Playwright end-to-end tests}"
CLIENT = r"    \resumeSubItem{Client \& Delivery}{Requirements and discovery with operations teams, demos and walkthroughs, scoping and estimation, stakeholder updates, production rollout and handover}"
V = {
 "AI-Engineer": dict(
  role="AI Engineer",
  summary=r"AI engineer shipping LLM and agent systems to production: agent platforms running 500+ agents at 1M+ requests/day, LLM gateways with routing, budgets and guardrails, red-team and eval gates before deploy, RAG and knowledge graphs agents can be audited on, and human-in-the-loop workflows. 4+ years shipping production platforms end-to-end in BFSI and health-tech - Python, TypeScript, Golang, Kubernetes, AWS. Independently built and launched \textbf{Praxis} (governed AI agents) and \textbf{OntoFlow} (governed knowledge graphs), both live.",
  skills=["Agents \\& LLMs", "AI Governance \\& Security", "Knowledge Graphs", "Languages \\& Backend", "Data \\& Infra", "Identity \\& Observability"]),
 "Full-Stack": dict(
  role="Senior Software Engineer, Full-Stack",
  summary=r"Senior full-stack engineer who owns products end to end: React and TypeScript front ends, Golang, Python and Node.js services, PostgreSQL, MongoDB and Redis, and the Kubernetes, AWS and identity underneath. 4+ years shipping production platforms at startups and in BFSI - query times cut from 1-2s to 10-15ms, 10M+ messages/day through a status service, claim completeness lifted from 23\% to 77\%. Independently designed, built and launched two live products, \textbf{Praxis} and \textbf{OntoFlow}, from database to UI to deployment.",
  skills=["Languages \\& Backend", FRONT, "Data \\& Infra", "Identity \\& Observability", "Agents \\& LLMs", "Knowledge Graphs"]),
 "Forward-Deployed-Engineer": dict(
  role="Forward Deployed Engineer",
  summary=r"Forward deployed engineer: I sit with the client, learn how their operation actually runs, and ship the system that runs it - backend, UI, infrastructure and identity - then stay through rollout. Worked directly with client teams at \textbf{Flagstar Bank} (at Mphasis) and \textbf{Aditya Birla Health Insurance} (at IHX), turning requirements into production platforms: agent systems running 500+ agents at 1M+ requests/day, and a claims document platform that lifted complete submissions from 23\% to 77\% in 2 weeks. 4+ years in BFSI and health-tech - TypeScript, Golang, Python, Kubernetes, AWS, Keycloak. Built and launched \textbf{Praxis} and \textbf{OntoFlow} solo.",
  skills=[CLIENT, "Agents \\& LLMs", "Languages \\& Backend", "Data \\& Infra", "Identity \\& Observability", "AI Governance \\& Security"],
  client={"\\resumeSubheading{Mphasis}": r"        \resumeItem{Client delivery}{Worked directly with Flagstar Bank's teams: understanding their operations, shaping requirements, and walking them through the platforms as they were built.}",
          "IHX - A Perfios Company}{Bangalore, India}\n    {Software Engineer}": r"        \resumeItem{Client delivery}{Worked directly with insurer teams such as Aditya Birla Health Insurance, from requirements through delivery of the document-processing platform.}"}),
 "Tech-Lead": dict(
  role="Tech Lead",
  summary=r"Tech lead who stays hands-on: leading teams of 3-5 engineers at Mphasis across three BFSI products (an agentic platform running 500+ agents at 1M+ requests/day, Rust-based BPO automation, and intelligent RPA), and before that a 2-engineer team at IHX as the go-to engineer for the platform, its infrastructure and identity. I set the architecture, review the designs and the code, and work directly with clients such as Flagstar Bank and Aditya Birla Health Insurance. 4+ years shipping production platforms end-to-end - TypeScript, Golang, Python, Kubernetes, AWS, Keycloak. Independently built and launched \textbf{Praxis} and \textbf{OntoFlow}.",
  skills=[r"    \resumeSubItem{Leadership}{Leading teams of 3-5, architecture and design reviews, code review, mentoring, scoping and estimation, client and stakeholder communication, production ownership}", "Agents \\& LLMs", "AI Governance \\& Security", "Languages \\& Backend", "Data \\& Infra", "Identity \\& Observability"]),
}
for name, v in V.items():
    s = base.replace(m.group(1), v["summary"], 1)
    s = s.replace(r"  {\LARGE \textbf{Shreyas M Kaushik}} \\ \vspace{4pt}", r"  {\LARGE \textbf{Shreyas M Kaushik}} \\ \vspace{3pt}" + "\n  {\\large " + v["role"] + r"} \\ \vspace{4pt}", 1)
    sk, block = skills_block(v["skills"])
    s = s.replace(sk.group(0), sk.group(1) + block + sk.group(3), 1)
    for anchor, item in v.get("client", {}).items():
        i = s.index(anchor); j = s.index(r"\resumeItemListStart", i) + len(r"\resumeItemListStart")
        s = s[:j] + "\n" + item + s[j:]
    (R / "variants").mkdir(exist_ok=True)
    (R / "variants" / f"{name}.tex").write_text(s)
    print("wrote", name)

import subprocess, shutil
out = R.parent / "cv"; out.mkdir(exist_ok=True)
tmp = R / "variants" / "pdf"; tmp.mkdir(exist_ok=True)
docs = {"general": R / "Shreyas-Kaushik.tex", **{n.lower(): R / "variants" / f"{n}.tex" for n in V}}
for slug, tex in docs.items():
    subprocess.run(["tectonic", "-X", "compile", str(tex), "--outdir", str(tmp)], check=True, capture_output=True)
    pdf = tmp / (tex.stem + ".pdf")
    shutil.copy(pdf, out / f"shreyas-kaushik-{slug}.pdf")
    if slug == "forward-deployed-engineer":
        shutil.copy(pdf, R.parent / "Shreyas-Kaushik.pdf")
    print("pdf", slug)
shutil.rmtree(tmp)
