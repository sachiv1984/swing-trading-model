import { splitEmphasis } from "./aiEmphasis";

const plain = text => ({ text, tag: null });
const bold = text => ({ text, tag: "strong" });
const italic = text => ({ text, tag: "em" });

describe("splitEmphasis", () => {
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
    ["italic", "needs to be *above* the stop", [plain("needs to be "), italic("above"), plain(" the stop")]],
    ["italic before punctuation", "(*above*).", [plain("("), italic("above"), plain(").")]],
    ["bold and italic together", "**WDC** is *below* it", [bold("WDC"), plain(" is "), italic("below"), plain(" it")]],
    ["three stars", "***now***", [bold("now")]],
    ["star list", "* one\n* two", [plain("* one\n* two")]],
    ["multiplication", "2*3*4", [plain("2*3*4")]],
    ["footnote stars", "5* and 4* ratings", [plain("5* and 4* ratings")]],
    ["one star with no partner", "Price *delayed", [plain("Price *delayed")]],
    ["across a line break", "**a\nb**", [plain("**a\nb**")]],
    ["HTML stays text", "**<b>x</b>**", [bold("<b>x</b>")]],
  ])("%s", (_name, input, expected) => {
    expect(splitEmphasis(input)).toEqual(expected);
  });

  test.each([[null], [undefined], [""], [42]])("%s gives no parts", input => {
    expect(splitEmphasis(input)).toEqual([]);
  });
});
