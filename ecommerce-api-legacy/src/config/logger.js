const format = (level, message) => `${new Date().toISOString()} ${level} ${message}\n`;

module.exports = Object.freeze({
    info: (message) => process.stdout.write(format('INFO', message)),
    error: (message) => process.stderr.write(format('ERROR', message)),
});
