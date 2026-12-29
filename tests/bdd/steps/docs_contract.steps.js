const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { Given, Then } = require("@cucumber/cucumber");

Given("the documentation file {string}", function (relativePath) {
  const absolutePath = path.resolve(process.cwd(), relativePath);
  assert.ok(fs.existsSync(absolutePath), `Expected file to exist: ${absolutePath}`);
  this.currentFilePath = absolutePath;
  this.currentFileContents = fs.readFileSync(absolutePath, "utf-8");
});

Then("it should include {string}", function (expectedText) {
  assert.ok(this.currentFileContents, "No file content is loaded in this scenario.");
  assert.ok(
    this.currentFileContents.includes(expectedText),
    `Expected file ${this.currentFilePath} to include: ${expectedText}`,
  );
});

Then("it should include {string} before {string}", function (first, second) {
  const contents = this.currentFileContents ?? "";
  const position = contents.indexOf(first);
  assert.ok(position >= 0, `Expected file ${this.currentFilePath} to include: ${first}`);
  assert.ok(
    contents.indexOf(second) > position,
    `Expected ${first} to come before ${second} in ${this.currentFilePath}`,
  );
});

Then("it should include each of:", function (dataTable) {
  assert.ok(this.currentFileContents, "No file content is loaded in this scenario.");
  const values = dataTable.raw().flat().map((value) => value.trim()).filter(Boolean);
  for (const value of values) {
    assert.ok(
      this.currentFileContents.includes(value),
      `Expected file ${this.currentFilePath} to include: ${value}`,
    );
  }
});

Then("the repository file {string} should exist", function (relativePath) {
  const absolutePath = path.resolve(process.cwd(), relativePath);
  assert.ok(fs.existsSync(absolutePath), `Expected file to exist: ${absolutePath}`);
});

Then("the repository file {string} should include {string}", function (relativePath, expectedText) {
  const contents = fs.readFileSync(path.resolve(process.cwd(), relativePath), "utf-8");
  assert.ok(contents.includes(expectedText), `Expected ${relativePath} to include: ${expectedText}`);
});

Then(
  "the workflow file {string} should stop its scan at least {int} minutes before the job limit",
  function (relativePath, margin) {
    const contents = fs.readFileSync(path.resolve(process.cwd(), relativePath), "utf-8");
    const limit = Number(contents.match(/timeout-minutes: (\d+)/)?.[1]);
    const runtime = Number(contents.match(/--max-runtime (\d+)/)?.[1]);
    assert.ok(limit - runtime >= margin, `Expected ${runtime} to be ${margin} below ${limit}`);
  },
);

Then("every workflow that uses {string} should include {string}", function (used, expectedText) {
  const directory = path.resolve(process.cwd(), ".github/workflows");
  const workflows = fs
    .readdirSync(directory)
    .map((name) => ({ name, text: fs.readFileSync(path.join(directory, name), "utf-8") }))
    .filter(({ text }) => text.includes(used));
  assert.ok(workflows.length > 0, `Expected at least one workflow to use: ${used}`);
  for (const { name, text } of workflows) {
    assert.ok(text.includes(expectedText), `Expected ${name} to include: ${expectedText}`);
  }
});

Then("the workflow should run on pull requests that change {string}", function (changedPath) {
  const trigger = this.currentFileContents.match(/^ {2}pull_request:\n(?: {4}.*\n)+/m);
  assert.ok(trigger, `Expected a pull_request trigger in ${this.currentFilePath}`);
  assert.ok(
    trigger[0].includes(`- ${changedPath}\n`),
    `Expected the pull_request trigger to include: ${changedPath}`,
  );
});
