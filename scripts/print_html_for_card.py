import json
import os
import sys

# F = Fungustober's notes


def generateHTML():
    output_html_file = "card.html"

    # Start creating the HTML file content
    html_content = """<html>
<head>
	<title>Card</title>
	<link rel="icon" type="image/x-icon" href="./img/favicon.png">
	<link rel="stylesheet" href="./resources/mana.css">
	<link rel="stylesheet" href="./resources/header.css">
	<link rel="stylesheet" href="./resources/card-text.css">
</head>
<script title="root">
	const rootPath = ".";
</script>
<style>
	@font-face {
		font-family: Beleren;
		src: url('./resources/beleren.ttf');
	}
	body {
		font-family: 'Helvetica', 'Arial', sans-serif;
		overscroll-behavior: none;
		margin: 0px;
		background-color: #f3f3f3;
	}
	a {
		text-decoration: none;
	}
	.banner-container {
		width: 100%;
		background-color: #bbbbbb;
		display: flex;
		justify-items: center;
		align-items: center;
	}
	.set-banner {
		font-family: Beleren;
		display: flex;
		gap: 30px;
		align-items: center;
		justify-items: center;
		font-size: 40px;
		color: #171717;
		margin: auto;
		padding-top: 10px;
		padding-bottom: 10px;
	}
	.set-banner img {
		width: 100px;
	}
	.image-grid {
		padding-top: 40px;
		width: 70%;
		max-width: 1000px;
		margin: auto;
		display: grid;
		grid-template-columns: minmax(200px, 2fr) minmax(200px, 2.5fr);
		gap: 30px;
		padding-bottom: 10px;
		justify-items: center;
	}
	.image-grid img {
		position: relative;
	}
	.card-image {
		float: left;
		width: 100%;
		max-width: 375px;
		height: auto;
		display: block;
	}
	.card-text {
		padding-top: 20px;
		padding-bottom: 20px;
		background: #fcfcfc;
		width: 100%;
		border: 1px solid #d5d9d9;
		border-top: 3px solid #171717;
		border-bottom: 3px solid #171717;
		border-radius: 6px;
		height: fit-content;
		min-height: 75%;
		margin-top: 3%;
		display: flex;
		flex-direction: column;
	}
	.designer-notes {
		padding-top: 10px;
		border-top: 1px solid #171717;
	}
	.card-text .printings {
		margin-top: auto;
		font-size: 12px;
		font-weight: bold;
		padding-bottom: 0px;
	}
	.printings {
		display: none;
	}
	.printings a {
		color: #1338be;
		text-decoration: none;
	}
	.printings a:hover {
		color: #0492c2;
	}
	.img-container {
		position: relative;
		align-self: center;
	}
	.img-container img {
		width: 100%;
		height: auto;
		border-radius: 3.733% / 2.677%;
	}
	.img-container .btn {
		background: url('./img/flip.png') no-repeat;
		background-size: contain;
		background-position: center;
		width: 15%;
		height: 11%;
		cursor: pointer;
		border: none;
		position: absolute;
		left: 50%;
		top: 48%;
		transform: translate(-50%, -50%);
		opacity: 0.5;
	}
	.img-container .btn:hover {
		background: url('./img/flip-hover.png') no-repeat;
		background-size: contain;
		background-position: center;
	}
	.img-container .h-img {
		transform: rotateY(0deg) rotate(90deg);
		width: 80%;
	}
	.img-container a {
		height: 100%;
		display: grid;
		justify-self: center;
		align-items: center;
		justify-items: center;
	}
	.img-container a > * {
		grid-row: 1;
		grid-column: 1;
	}
	.hidden {
		display: none;
	}
</style>
<body>
	"""

    with open(
        os.path.join("scripts", "snippets", "header.txt"), encoding="utf-8-sig"
    ) as f:
        snippet = f.read()
        html_content += snippet

    html_content += """

	<input type="text" id="display" class="hidden" value="cards-and-text"> <!-- here to make img-container-defs snippet work properly -->
	<div class="banner-container">
		<a class="set-banner" id="set-banner">
			<img class="set-logo" id="set-banner-logo">
			<div class="set-title" id="set-banner-title"></div>
		</a>
	</div>

	<div class="grid-container" id="grid">
	</div>

	<div id="mse-actions" style="max-width: 1000px; margin: 12px auto 8px; display: flex; justify-content: flex-end; gap: 8px;">
		<button type="button" id="copy-img-btn">Copy Image</button>
		<button type="button" id="copy-mse-btn">Copy to MSE</button>
		<span id="copy-mse-status" style="align-self: center; font-size: 13px;"></span>
	</div>

	<div id="mse-notes-box" style="max-width: 1000px; margin: 0 auto 32px; padding: 12px; background: #fcfcfc; border: 1px solid #d5d9d9; border-radius: 6px;">
		<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
			<strong style="font-size: 13px;">Card Notes / Tags</strong>
			<button type="button" id="copy-notes-btn">Copy Notes</button>
		</div>
		<textarea id="mse-notes-text" rows="4" readonly style="width: 100%; box-sizing: border-box; font-family: monospace; font-size: 12px;"></textarea>
	</div>

	<script>
		let card_list_arrayified = [];
		let specialchars = "";
        let card = null

		document.addEventListener("DOMContentLoaded", async function () {
			"""

    with open(
        os.path.join("scripts", "snippets", "load-files.txt"), encoding="utf-8-sig"
    ) as f:
        snippet = f.read()
        html_content += snippet

    html_content += """
			await fetch(rootPath + '/lists/all-sets.json')
					.then(response => response.json())
					.then(json => {
						set_list = json;
				}).catch(error => console.error('Error:', error));

			const params = new URLSearchParams(window.location.search);

			const set = params.get('set');
			const num = params.get('num');
			const name = params.get('name');

			for (const c of card_list_arrayified)
			{
				if (c.card_name == name && c.set == set && c.number == num)
				{
					card = c;
					break;
				}
			}

			var link = document.querySelector("link[rel~='icon']");
			link.href = rootPath + '/sets/' + set + '-files/icon.png';

			document.title = name;

			const banner = document.getElementById("set-banner");
			const banner_logo = document.getElementById("set-banner-logo");
			const banner_title = document.getElementById("set-banner-title");

			banner.href = rootPath + '/sets/' + set;
			banner_logo.src = rootPath + '/sets/' + set + '-files/icon.png';

			for (const set_stats of set_list.sets)
			{
				if (set_stats.set_code == set)
				{
					banner_title.innerHTML = set_stats.set_name;
					break;
				}
			}

			if (card) {
				document.getElementById("grid").appendChild(gridifyCard(card, false, card.rotated));
			}

			function formatMseSymbols(text = "") {
				return String(text).replace(/\\[\\/?i\\]/gi, "").replace(/\\{([^}]+)\\}/g, (_, sym) => `<sym>${sym.toUpperCase()}</sym>`);
			}

			function splitTypeLine(typeLine = "") {
				const normalized = String(typeLine).replace(/[—–]/g, "—");
				const [superType = "", subType = ""] = normalized.split("—", 2);
				return { super_type: superType.trim(), sub_type: subType.trim() };
			}

			function resolveMseStylesheet(c, fallback = "m15-altered") {
				if (!c) return fallback;
				return (
					c.mse_stylesheet ||
					c.stylesheet ||
					c.frame_code ||
					c.frame ||
					fallback
				);
			}

			function formatMseNotes(card) {
				if (!card) return "";
				const lines = [];

				if (Array.isArray(card.tags)) {
					for (const rawTag of card.tags) {
						const clean = String(rawTag).replace(/^!tag[\\u0001\\s]+/i, "").trim();
						if (clean) {
							lines.push(`!tag\\u0001${clean}`);
						}
					}
				}

				let rawNotes = "";
				if (card.notes) {
					rawNotes = String(card.notes);
				} else if (card.designer_notes) {
					const tmp = document.createElement("div");
					tmp.innerHTML = card.designer_notes;
					rawNotes = tmp.textContent || tmp.innerText || "";
				}

				if (rawNotes) {
					for (const line of rawNotes.replace(/\\r\\n?/g, "\\n").split("\\n")) {
						const trimmed = line.trim();
						if (!trimmed) continue;

						const tagMatch = trimmed.match(/^!tag[\\u0001\\s]+(.+)$/i);
						if (tagMatch) {
							const formatted = `!tag\\u0001${tagMatch[1].trim()}`;
							if (!lines.includes(formatted)) {
								lines.push(formatted);
							}
						} else {
							lines.push(trimmed);
						}
					}
				}

				return lines.join("\\n");
			}

			function buildMseClipboardPayload(c, { stylesheet = "m15-altered", setCode = "" } = {}) {
				const { super_type, sub_type } = splitTypeLine(c.type || "");
				const pt = String(c.pt || "");
				const [power = "", toughness = ""] = pt.includes("/")
					? pt.split("/", 2).map((s) => s.trim())
					: [pt.trim(), ""];
				const flavorRaw = String(c.flavor_text || "").replace(/\\[\\/?i\\]/gi, "").trim();

				const payload = [{
					data: {
						name: c.card_name || c.name || "",
						casting_cost: String(c.cost || "").replace(/[{}]/g, ""),
						super_type,
						sub_type,
						rarity: String(c.rarity || "common").toLowerCase(),
						power,
						toughness,
						loyalty: String(c.loyalty || ""),
						flavor_text: flavorRaw ? `<i-flavor>${flavorRaw}</i-flavor>` : "",
						rule_text: formatMseSymbols(c.rules_text || ""),
						card_code_text: c.set || setCode || String(c.number || ""),
					},
					mse_object_type: "card",
					stylesheet,
				}];

				return `<mse-card-data>${JSON.stringify(payload)}</mse-card-data>`;
			}

			function getActiveCardImage() {
				const grid = document.getElementById("grid");
				if (!grid) return null;
				const imgs = Array.from(grid.querySelectorAll(".img-container img"));
				return (
					imgs.find((img) => img.complete && img.naturalWidth > 0 && img.offsetParent !== null) ||
					imgs.find((img) => img.complete && img.naturalWidth > 0) ||
					null
				);
			}

			async function copyCroppedCardImage(cropInsetRatio = 0) {
				if (!navigator.clipboard?.write || typeof ClipboardItem === "undefined") {
					throw new Error("Image clipboard API unavailable");
				}
				const img = getActiveCardImage();
				if (!img) throw new Error("No card image found");

				const sw = img.naturalWidth;
				const sh = img.naturalHeight;
				const insetX = Math.round(sw * cropInsetRatio);
				const insetY = Math.round(sh * cropInsetRatio);
				const cw = Math.max(1, sw - insetX * 2);
				const ch = Math.max(1, sh - insetY * 2);

				const canvas = document.createElement("canvas");
				canvas.width = cw;
				canvas.height = ch;
				const ctx = canvas.getContext("2d");
				ctx.drawImage(img, insetX, insetY, cw, ch, 0, 0, cw, ch);

				const blob = await new Promise((resolve, reject) => {
					canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("toBlob failed"))), "image/png");
				});

				await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
			}

			const copyBtn = document.getElementById("copy-mse-btn");
			const copyStatus = document.getElementById("copy-mse-status");
			if (copyBtn && card) {
				copyBtn.addEventListener("click", async () => {
					const payload = buildMseClipboardPayload(card, {
						stylesheet: resolveMseStylesheet(card),
						setCode: set,
					});
					try {
						await navigator.clipboard.writeText(payload);
						copyStatus.textContent = "Copied MSE card data!";
					} catch {
						copyStatus.textContent = "Clipboard blocked — check browser permissions.";
					}
				});
			}

			const copyImgBtn = document.getElementById("copy-img-btn");
			if (copyImgBtn && card) {
				copyImgBtn.addEventListener("click", async () => {
					try {
						await copyCroppedCardImage(0);
						copyStatus.textContent = "Copied card image!";
					} catch {
						copyStatus.textContent = "Image copy failed (CORS/browser restriction).";
					}
				});
			}

			const notesBox = document.getElementById("mse-notes-text");
			const copyNotesBtn = document.getElementById("copy-notes-btn");
			if (notesBox && card) {
				notesBox.value = formatMseNotes(card);
			}
			if (copyNotesBtn && notesBox) {
				copyNotesBtn.addEventListener("click", async () => {
					notesBox.select();
					try {
						await navigator.clipboard.writeText(notesBox.value);
						copyStatus.textContent = "Copied notes!";
					} catch {
						document.execCommand("copy");
						copyStatus.textContent = "Copied notes!";
					}
				});
			}

			other_printings = [];
			if (card) {
				for (const c of card_list_arrayified)
				{
					if (c.card_name == card.card_name && c.cost == card.cost && !c.shape.includes("Token") && (c.set != card.set || c.number != card.number))
					{
						other_printings.push(c);
					}
				}
			}

			if (other_printings.length > 0)
			{
				const printings = document.createElement("div");
				printings.className = "printings";
				printings.id = "other-printings";
				printings.innerText = "Other Printings: ";

				for (let i = 0; i < other_printings.length; i++)
				{
					const printing = other_printings[i];
					const setlink = document.createElement("a");
					setlink.innerText = printing.set;

					const url = new URL(rootPath + '/card', window.location.href.split('?')[0].split('/').slice(0, -1).join('/') + '/');
					const params = {
						set: printing.set,
						num: printing.number,
						name: printing.card_name
					}
					for (const key in params) {
						url.searchParams.append(key, params[key]);
					}
					setlink.href = url.pathname + url.search;

					printings.appendChild(setlink);
					if (i != other_printings.length - 1)
					{
						const dot = document.createElement("text");
						dot.innerText = " • ";
						printings.appendChild(dot);
					}
				}

				document.getElementById("card-text").appendChild(printings);
				document.getElementById("other-printings").style.display = "block";
			}
		});

		"""

    with open(
        os.path.join("scripts", "snippets", "tokenize-symbolize.txt"),
        encoding="utf-8-sig",
    ) as f:
        snippet = f.read()
        html_content += snippet

    html_content += """

		function gridifyCard(card_stats, card_text = false, rotate_card = false, designer_notes = true) {
			const activeCard = card_stats || card;
			if (!activeCard) return document.createElement("div");
			card_stats = activeCard;
			const card_name = card_stats.card_name;

		"""

    with open(
        os.path.join("scripts", "snippets", "img-container-defs.txt"),
        encoding="utf-8-sig",
    ) as f:
        snippet = f.read()
        html_content += snippet

    html_content += """

		document.getElementById("search").addEventListener("keypress", function(event) {
			if (event.key === "Enter") {
				event.preventDefault();
				search();
			}
		});

		function search() {
			const url = new URL(rootPath + '/search', window.location.href.split('?')[0].split('/').slice(0, -1).join('/') + '/');
			url.searchParams.append('search', document.getElementById("search").value);
			window.location.href = url.pathname + url.search;
		}

		"""

    with open(
        os.path.join("scripts", "snippets", "random-card.txt"), encoding="utf-8-sig"
    ) as f:
        snippet = f.read()
        html_content += snippet

    html_content += """
	</script>
</body>
</html>"""

    # Write the HTML content to the output HTML file
    with open(output_html_file, "w", encoding="utf-8-sig") as file:
        file.write(html_content)
