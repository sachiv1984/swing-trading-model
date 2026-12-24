import { splitBold } from "./boldText";

const plain = text => ({ text, bold: false });
const bold = text => ({ text, bold: true });

describe("splitBold", () => {
  test.each([
    ["no marks", "WDC is below its stop.", [plain("WDC is below its stop.")]],
    ["middle", "Your **WDC** stop", [plain("Your "), bold("WDC"), plain(" stop")]],
    ["whole text", "**WDC**", [bold("WDC")]],
    ["one character", "**A** b", [bold("A"), plain(" b")]],
    ["two next to each other", "**a****b**", [bold("a"), bold("b")]],
    ["figures and symbols", "by **$75.37 (~17.4%)**.", [plain("by "), bold("$75.37 (~17.4%)"), plain(".")]],
    ["no closing mark", "Your **WDC stop", [plain("Your **WDC stop")]],
    ["only marks", "****", [plain("****")]],
    ["space inside", "2 ** 3 ** 4", [plain("2 ** 3 ** 4")]],
    ["single stars", "a *b* c", [plain("a *b* c")]],
    ["across a line break", "**a\nb**", [plain("**a\nb**")]],
    ["HTML stays text", "**<b>x</b>**", [bold("<b>x</b>")]],
  ])("%s", (_name, input, expected) => {
    expect(splitBold(input)).toEqual(expected);
  });

  test.each([[null], [undefined], [""], [42]])("%s gives no parts", input => {
    expect(splitBold(input)).toEqual([]);
  });
});
