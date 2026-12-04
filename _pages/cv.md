---
layout: archive
title: "CV"
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

{% include base_path %}

Education
======
* Ph.D in Science, Nagoya University, 2021
* M.S. in Science, Nagoya University, 2018
* B.S. in Science, Sophia University, 2016

Work experience
======
* August 2026 - present: Project Researcher
  * [Ishigakijima Astronomical Observatory](https://murikabushi.jp/), Public Relations Center, National Astronomical Observatory of Japan (NAOJ)

* August 2023 - July 2026: Postdoctoral Researcher
  * Tsinghua University
  * Selected as ShuiMu Fellow
  * Supervisor: Yi Mao

* May 2021 - April 2023: Postdoctoral Researcher
  * University of Melbourne
  * JSPS overseas research fellow
  * Supervisor: Rachel Webster
  
* April 2019 - March 2021: JSPS Research Fellow (DC2)
  * Nagoya University
  * JSPS Research Fellowships for Young Scientists
  * Supervisor: Naoshi Sugiyama

Skills
======
* Python
* Jupyter Notebook
* Fortran 90
* C/C++
* LaTeX
* Bash
* Git/GitHub
* Cursor

Publications
======
  <ul>{% for post in site.publications reversed %}
    {% include archive-single-cv.html %}
  {% endfor %}</ul>
  
Talks
======
  <ul>{% assign talks_sorted = site.talks | sort: "date" | reverse %}{% for post in talks_sorted %}
    {% include archive-single-talk-cv.html  %}
  {% endfor %}</ul>
  
Teaching
======
To be constructed

{% if false %}
  <ul>{% for post in site.teaching reversed %}
    {% include archive-single-teaching-cv.html %}
  {% endfor %}</ul>
{% endif %}
  
Service and leadership
======
Workshop organization

* [SKA-Japan Science Workshop 2026](https://sites.google.com/view/ska-japan-2026), November 30 – December 1, 2026, NAOJ Mitaka Campus (hybrid)
* [SKA-Japan Science Workshop 2026](https://sites.google.com/view/skajp-sciencebook2026), April 1–3, 2026, Nagoya University (hybrid)
* [4th 21cm-line Mini-Workshop](https://sites.google.com/view/4th-21cm-line-mini-workshop), October 7–8, 2025, Kumamoto University
* [SKA-Japan Science Workshop](https://sites.google.com/view/skajp-swg-workshop), December 16–17, 2024, NAOJ Mitaka Campus
* [3rd 21cm-line Mini-Workshop](https://sites.google.com/view/3rd-21cm-line-mini-workshop), August 1–2, 2024, NAOJ Mitaka Campus
* [2nd 21cm-line Mini-Workshop](https://sites.google.com/view/21cm-line-mini-workshop), September 19, 2023, Nagoya University (hybrid)
