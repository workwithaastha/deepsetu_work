"""Build the proposal for Kanpur Institute of Technology: the common proposal plus an internship page.

Usage: uv run --with pillow --with segno python tools/build_kit_proposal.py
Writes pdf/DeepSetu_Proposal_KIT.pdf. Nothing is sent.
"""
import build_brochure as brochure
import build_proposal as proposal

OUT = brochure.ROOT / "pdf" / "DeepSetu_Proposal_KIT.pdf"

TRACKS = [
    ("Sales", "Lead generation, client conversations, follow-ups and closing support, with guidance on how a real sales pipeline works."),
    ("Human Resources", "Recruitment support, candidate screening, interview coordination and onboarding, alongside our HR team."),
    ("Operations", "Planning and coordination of day-to-day work, training delivery support, documentation and process tracking."),
    ("Digital Marketing", "Social media content, campaigns, outreach and basic analytics for a growing education brand."),
]
GAIN = ["Real work on live company tasks", "Guidance from working professionals",
        "Experience that strengthens a resume", "A practical start for placement interviews"]

PAGE = f"""<h2>Internship opportunities</h2>
<p class="lead">Along with training, DeepSetu AI Technologies offers internships to KIT students in four business functions.</p>
<div style="margin-top:6mm">{proposal.rows(TRACKS)}</div>
<h2 class="sub">What interns gain</h2>
<div class="panel">{brochure.ticks(GAIN)}</div>
<p class="note">Internship structure and batches are planned together with the college.</p>"""

if __name__ == "__main__":
    proposal.main(OUT, "Kanpur Institute of Technology", [PAGE])
