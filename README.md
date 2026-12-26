<p align="center">
  <img src="assets/hero.svg" width="100%" alt="Asad Ullah Rasheed, BS Software Engineering student at Iqra University, Islamabad. Building things that see, think and respond.">
</p>

<p align="center">
  <a href="https://asadullah-dev1.github.io/"><b>Portfolio</b></a> &nbsp;·&nbsp;
  <a href="https://www.linkedin.com/in/asadullahdev/">LinkedIn</a> &nbsp;·&nbsp;
  <a href="https://leetcode.com/u/asadullah-dev1/">LeetCode</a> &nbsp;·&nbsp;
  <a href="mailto:asadullahdev001@gmail.com">Email</a> &nbsp;·&nbsp;
  <a href="https://github.com/asadullah-dev1?tab=repositories">All&nbsp;repos</a>
</p>

I'm Asad, a BS Software Engineering student at Iqra University in Islamabad. I learn by building: my C++ practice repo is a running log of everything from pointers and structs to all five kinds of inheritance, and I completed C++ tasks for the CodeAlpha internship.

Lately I've been taking those foundations to the browser and to computer vision. In [Hookah Baar](https://github.com/asadullah-dev1/hookah-bar), MediaPipe watches your hand and face so you can pick up a virtual pipe and blow smoke rings. Next, I want to get stronger at data structures and algorithms, Python and AI, and gain real-world experience through software engineering internships.

## Spotlight: [Hookah Baar](https://github.com/asadullah-dev1/hookah-bar)

A webcam toy that runs entirely in the browser. Grab the pipe with your hand, bring it to your lips, breathe in, then blow out smoke. If your lips are round, you blow smoke rings. It's purely visual: no real smoking involved.

<p align="center">
  <img src="assets/spotlight-hookah.svg" width="100%" alt="How Hookah Baar works: webcam video, MediaPipe hand and face landmarks, a pick, mouth, inhale, blow state machine, then canvas smoke and Web Audio sounds.">
</p>

<details>
<summary><b>How does it know when you're blowing smoke?</b></summary>
<br>

On every frame, MediaPipe's Face Landmarker gives a score from 0 to 1 for each facial expression ("blendshapes"). The game uses three of them:

- **Round lips** = the higher of `mouthPucker` and `mouthFunnel`, above `0.30`. You need round lips to inhale, and they turn the exhale into smoke rings (one every 1.6 s).
- **Open mouth** = `jawOpen` above `0.10`. Once the pipe leaves your lips, an open mouth (or round lips) starts the smoke.
- **Strength** = `0.6 + min(0.8, jawOpen × 2 + lips)`. The wider you open, the thicker the cloud.

Every threshold lives in a single `CONFIG` object at the top of [`script.js`](https://github.com/asadullah-dev1/hookah-bar/blob/main/script.js), so the game is easy to tune.

</details>

[Live demo](https://asad-hookah-baar.netlify.app/) &nbsp;·&nbsp; [Code](https://github.com/asadullah-dev1/hookah-bar)

## Selected work

<table>
  <tr>
    <td width="72" align="center"><img src="assets/icons/portfolio.svg" width="52" alt=""></td>
    <td>
      <a href="https://github.com/asadullah-dev1/asadullah-dev1.github.io"><b>Portfolio site</b></a> &nbsp;<sub><b>HTML · CSS · JS · Three.js · GSAP</b></sub><br>
      My personal site, with a morphing 3D knot, scroll-triggered reveals and tilt cards. <a href="https://asadullah-dev1.github.io/">Visit&nbsp;↗</a>
    </td>
  </tr>
  <tr>
    <td width="72" align="center"><img src="assets/icons/bank.svg" width="52" alt=""></td>
    <td>
      <a href="https://github.com/asadullah-dev1/bank-management-system"><b>Bank Management System</b></a> &nbsp;<sub><b>C++</b></sub><br>
      A console bank with admin login, PIN authentication, transfers and account blocking. My first-semester project.
    </td>
  </tr>
  <tr>
    <td width="72" align="center"><img src="assets/icons/codealpha.svg" width="52" alt=""></td>
    <td>
      <a href="https://github.com/asadullah-dev1/codealpha_tasks"><b>CodeAlpha internship tasks</b></a> &nbsp;<sub><b>C++ · OOP</b></sub><br>
      A CGPA calculator and an object-oriented banking system where every account keeps its own transaction history.
    </td>
  </tr>
  <tr>
    <td width="72" align="center"><img src="assets/icons/cpp.svg" width="52" alt=""></td>
    <td>
      <a href="https://github.com/asadullah-dev1/cpp-practice"><b>C++ practice</b></a> &nbsp;<sub><b>C++</b></sub><br>
      My learning log, from loops and recursion to pointers, structs, classes and single, multiple, multilevel, hierarchical and hybrid inheritance.
    </td>
  </tr>
</table>

## Toolbox

<p align="center">
  <img src="assets/toolbox.svg" width="100%" alt="Build with: C++, JavaScript, HTML5, CSS, Git, GitHub, VS Code. Learning and exploring: Python, data structures and algorithms on LeetCode, MediaPipe computer vision, Three.js. Core concepts: OOP and inheritance, pointers and references, structs and enums, recursion, function overloading, input validation.">
</p>

## Activity

<p align="center">
  <img src="assets/activity.svg" width="100%" alt="My public GitHub activity over the last 12 months: contributions, active days, streaks, public repositories and a contribution heatmap.">
</p>

<details>
<summary><b>Where do these numbers come from?</b></summary>
<br>

A [GitHub Action](.github/workflows/activity.yml) runs every morning. It asks GitHub's GraphQL API for my contribution calendar, then [`scripts/activity.py`](scripts/activity.py) redraws the card. It uses only Python's standard library, with no third-party stats service, and commits the card only when something has changed. The streaks count consecutive days with at least one contribution.

</details>

## Currently exploring

<table>
  <tr>
    <td width="72"><b>Now</b></td>
    <td>Data structures &amp; algorithms in C++, starting my <a href="https://github.com/asadullah-dev1/leetcode-solutions">LeetCode log</a> · Python fundamentals in <a href="https://github.com/asadullah-dev1/python-learning-journey">python-learning-journey</a></td>
  </tr>
  <tr>
    <td width="72"><b>Next</b></td>
    <td>AI and computer vision beyond browser demos · building more complete web projects</td>
  </tr>
  <tr>
    <td width="72"><b>Goal</b></td>
    <td>A software engineering internship where I can ship real features and learn from an experienced team</td>
  </tr>
</table>

## Connect

<p align="center">
  <a href="https://asadullah-dev1.github.io/"><img src="assets/connect/portfolio.svg" height="44" alt="Portfolio"></a>
  <a href="https://www.linkedin.com/in/asadullahdev/"><img src="assets/connect/linkedin.svg" height="44" alt="LinkedIn"></a>
  <a href="https://leetcode.com/u/asadullah-dev1/"><img src="assets/connect/leetcode.svg" height="44" alt="LeetCode"></a>
  <a href="mailto:asadullahdev001@gmail.com"><img src="assets/connect/email.svg" height="44" alt="Email"></a>
</p>

<p align="center">
  <img src="assets/footer.svg" width="100%" alt="Thanks for stopping by.">
</p>
