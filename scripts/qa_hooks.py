#!/usr/bin/env python3
"""Project-specific QA hooks for `vinceof36/mabu-forest-2026`.
Auto-loaded by `web-dual-qa-redteam/scripts/qa_runner.py` for checks A2.6 & A5.3.
"""

from __future__ import annotations

import os
import re
from typing import Any


def check_html_hooks(soup: Any, ctx: Any) -> None:
    """A2.6: Verify No.01–No.81 film numbering, timeline monotonicity, and P120/121 12:50."""
    # 1. Continuous film numbers No.01–No.81
    film_nums: list[int] = []
    for el in soup.select(".meta-num"):
        m = re.match(r"No\.(\d+)(?:–(\d+))?", el.get_text(strip=True))
        if m:
            a = int(m.group(1))
            b = int(m.group(2)) if m.group(2) else a
            film_nums.extend(range(a, b + 1))
    expected_nums = list(range(1, 82))
    if sorted(film_nums) != expected_nums:
        missing = sorted(set(expected_nums) - set(film_nums))
        ctx.fail_high("A2.6", f"Film numbers not continuous 1..81: count={len(film_nums)}, missing={missing[:10]}")

    # 2. P120/P121 Bad flip card real EXIF time (12:50)
    bad_card = soup.find(id="badFlipCard")
    if not bad_card:
        ctx.fail_high("A2.6", "Missing #badFlipCard element")
    elif bad_card.get("data-time") != "12:50":
        ctx.fail_high("A2.6", f"Bad flip card data-time mismatch: {bad_card.get('data-time')} (expected 12:50)")

    # 3. Mainline chapter timeline monotonicity
    for ch in soup.select("section.chapter"):
        cid = ch.get("id")
        times: list[tuple[str, int]] = []
        for node in ch.select(".chapter-body > :not(.reel-band) .meta-time"):
            t = node.get_text(strip=True)
            m = re.match(r"(\d\d):(\d\d)", t)
            if m:
                times.append((t, int(m.group(1)) * 60 + int(m.group(2))))
        for i in range(1, len(times)):
            prev_t, prev_m = times[i - 1]
            curr_t, curr_m = times[i]
            if curr_m < prev_m - 2:
                ctx.fail_high("A2.6", f"Timeline backwards jump in {cid}: {prev_t} -> {curr_t}")

    ctx.pass_check("A2.6", "No.01–No.81 continuous, P120/121=12:50, and mainline timeline monotonic")


def check_browser_hooks(page: Any, viewport: str, theme: str, ctx: Any) -> None:
    """A5.3: Mabu Forest project-specific interactive active-state geometry checks."""
    # Mobile Portrait Light: V17 subtitle clearance above native control bar
    if viewport == "mobile_port" and theme == "light":
        page.locator("#v17Video").scroll_into_view_if_needed()
        page.locator("#v17Transcript .cue-chip").first.click()
        page.wait_for_timeout(350)
        v17_mob = page.evaluate(
            """() => {
              const vid = document.getElementById('v17Video');
              const pill = document.getElementById('v17CinemaPill');
              const vr = vid.getBoundingClientRect();
              const pr = pill.getBoundingClientRect();
              return {
                clearance: Math.round(vr.bottom - pr.bottom),
                txt: document.getElementById('v17CinemaText')?.textContent || ''
              };
            }"""
        )
        if v17_mob["clearance"] < 60:
            ctx.fail_high("A5.3", f"Mobile V17 subtitle pill too close to controls: clearance={v17_mob['clearance']}px (<60px)")
        page.locator(".video-card-cinema").screenshot(path=os.path.join(ctx.shot_dir, "mobile_light_v17_active.png"))
        return

    if not (viewport == "desktop" and theme == "light"):
        return

    # 1. Footprint map washi tape corners & non-clipped subtitles
    map_geom = page.evaluate(
        """() => {
          const paper = document.querySelector('.map-paper').getBoundingClientRect();
          const wl = document.querySelector('.map-washi-l').getBoundingClientRect();
          const wr = document.querySelector('.map-washi-r').getBoundingClientRect();
          const clipped = Array.from(document.querySelectorAll('.map-stop-text small'))
            .filter(el => el.scrollWidth > el.clientWidth + 1)
            .map(el => el.textContent);
          return {
            leftDist: Math.round(wl.left - paper.left),
            rightDist: Math.round(paper.right - wr.right),
            gapBetween: Math.round(wr.left - wl.right),
            clipped
          };
        }"""
    )
    if map_geom["gapBetween"] < 200 or map_geom["leftDist"] > 100 or map_geom["rightDist"] > 100:
        ctx.fail_high("A5.3", f"Footprint map washi tapes misplaced: {map_geom}")
    if map_geom["clipped"]:
        ctx.fail_high("A5.3", f"Footprint map stop subtitles clipped: {map_geom['clipped']}")

    # 2. Portrait video blurred poster backdrop lazily hydrates on scroll
    bg_ok = page.evaluate(
        """async () => {
          const els = Array.from(document.querySelectorAll('.video-stage-port[data-poster-bg]'));
          for (const el of els) {
            el.scrollIntoView({ behavior: 'instant', block: 'center' });
            await new Promise(r => setTimeout(r, 80));
          }
          return els.length > 0 && els.every(el => el.style.getPropertyValue('--poster-bg').includes('url('));
        }"""
    )
    if not bg_ok:
        ctx.fail_high("A5.3", "Portrait video blurred backdrop --poster-bg did not hydrate on scroll")

    # 2b. No.32 (P137) couple keepsake button toggles state without triggering lightbox
    couple_btn = page.locator("#coupleKeepsakeBtn")
    if couple_btn.count() > 0:
        couple_btn.scroll_into_view_if_needed()
        couple_btn.click()
        page.wait_for_timeout(160)
        couple_ok = page.evaluate(
            """() => ({
              pressed: document.getElementById('coupleKeepsakeBtn')?.getAttribute('aria-pressed'),
              cherished: document.querySelector('.polaroid-couple')?.classList.contains('is-cherished'),
              lbHidden: document.getElementById('lightbox')?.hidden
            })"""
        )
        if couple_ok["pressed"] != "true" or not couple_ok["cherished"] or not couple_ok["lbHidden"]:
            ctx.fail_blocker("A5.3", f"No.32 couple keepsake interaction failed: {couple_ok}")
        page.locator(".polaroid-couple").screenshot(path=os.path.join(ctx.shot_dir, "desktop_couple_keepsake.png"))
        couple_btn.click()

    # 3. Bad flip card (P120 <-> P121) frame toggle & real time 12:50
    page.locator("#badFlipBtn").scroll_into_view_if_needed()
    page.locator("#badFlipBtn").click()
    if page.locator("#badFlipCard").get_attribute("data-frame") != "1":
        ctx.fail_blocker("A5.3", "Bad flip card failed to switch frame to 1")
    pill_txt = page.locator("#badFramePill").text_content() or ""
    if "12:50" not in pill_txt:
        ctx.fail_high("A5.3", f"Bad flip pill missing real EXIF time 12:50: {pill_txt}")

    # 4. Sandpit compare slider (P195 <-> P198) extremes + active button sync
    page.locator('[data-compare-set="88"]').scroll_into_view_if_needed()
    page.locator('[data-compare-set="88"]').click()
    sand_ok = page.evaluate(
        """() => {
          const rng = document.getElementById('sandRange').value;
          const b88 = document.querySelector('[data-compare-set="88"]').classList.contains('craft-btn-primary');
          const b50 = document.querySelector('[data-compare-set="50"]').classList.contains('craft-btn-primary');
          return { rng, b88, b50 };
        }"""
    )
    if sand_ok["rng"] != "88" or not sand_ok["b88"] or sand_ok["b50"]:
        ctx.fail_blocker("A5.3", f"Sandpit compare slider/active-button sync failed: {sand_ok}")

    # 5. Frog true 2.2x spotlight magnifier + non-overlapping label (P274)
    page.locator("#frogStage").scroll_into_view_if_needed()
    ctx.wait_visible_imgs(page)
    page.locator("#frogHintBtn").click()
    page.wait_for_timeout(250)
    frog_geom = page.evaluate(
        """() => {
          const st = document.getElementById('frogStage');
          const lens = document.getElementById('frogLens');
          const lbl = document.querySelector('.frog-ring-label');
          const sr = st.getBoundingClientRect();
          const lr = lens.getBoundingClientRect();
          const br = lbl.getBoundingClientRect();
          const m = (lens.style.backgroundSize || '').match(/([\\d.]+)px\\s+([\\d.]+)px/);
          const bgW = m ? parseFloat(m[1]) : 0;
          const bgH = m ? parseFloat(m[2]) : 0;
          const stageRatio = sr.width / sr.height;
          const bgRatio = bgH ? bgW / bgH : 0;
          return {
            showHint: st.classList.contains('show-hint'),
            zoomX: Number((bgW / sr.width).toFixed(2)),
            zoomY: Number((bgH / sr.height).toFixed(2)),
            ratioDiff: Number((Math.abs(stageRatio - bgRatio) / stageRatio).toFixed(4)),
            overlap: br.bottom > lr.top + 2
          };
        }"""
    )
    if not frog_geom["showHint"] or frog_geom["zoomX"] < 2.0 or frog_geom["zoomY"] < 2.0 or frog_geom["ratioDiff"] > 0.05:
        ctx.fail_blocker("A5.3", f"Frog magnifier failed true 2.2x check: {frog_geom}")
    if frog_geom["overlap"]:
        ctx.fail_blocker("A5.3", f"Frog magnifier lens overlaps label: {frog_geom}")
    page.locator(".frog-showcase").screenshot(path=os.path.join(ctx.shot_dir, "desktop_frog_active.png"))

    # 6. V17 cinema subtitle cue seek + inline native track hidden (prevents double captions)
    page.locator("#v17Transcript .cue-chip").first.click()
    page.wait_for_timeout(220)
    v17_ok = page.evaluate(
        """() => {
          const v = document.getElementById('v17Video');
          if (!v) return { ok: false, reason: 'V17 not found' };
          const track = v.querySelector('track[src*="V17.vtt"]');
          const subTxt = document.getElementById('v17CinemaText')?.textContent || '';
          const nativeMode = v.textTracks && v.textTracks.length ? v.textTracks[0].mode : 'none';
          return { ok: !!track && subTxt.includes('不要嚇牠') && nativeMode !== 'showing', nativeMode, subTxt };
        }"""
    )
    if not v17_ok.get("ok"):
        ctx.fail_blocker("A5.3", f"V17 cinema subtitle/native-track check failed: {v17_ok}")

    # 7. Ch.6 twilight -> Passport footer day sky restoration + 6/6 SVG stamp collector
    page.locator("#ch6").scroll_into_view_if_needed()
    page.wait_for_timeout(320)
    sky_ch6 = page.evaluate("document.documentElement.dataset.sky")
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_timeout(360)
    sky_pass = page.evaluate("document.documentElement.dataset.sky")
    if sky_pass != "day":
        ctx.fail_high("A5.3", f"Passport footer did not restore day sky: ch6={sky_ch6}, passport={sky_pass}")
    page.locator("#passportStampAll").click()
    page.wait_for_timeout(200)
    if page.locator("#passportMiniCount").text_content() != "6/6":
        ctx.fail_blocker("A5.3", "Passport stamp-all failed to reach 6/6")
    page.locator("#passport").screenshot(path=os.path.join(ctx.shot_dir, "desktop_passport_stamped.png"))

    ctx.pass_check("A5.3", f"All 7 Mabu Forest interactive hooks passed (frog={frog_geom['zoomX']}x, sky={sky_ch6}->{sky_pass})")
