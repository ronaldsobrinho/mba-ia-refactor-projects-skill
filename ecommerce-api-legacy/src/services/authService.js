const crypto = require('crypto');

const SALT_BYTES = 16;
const KEY_LENGTH = 64;

module.exports = function createAuthService(config) {
    const deriveKey = (password, salt) => crypto.scryptSync(password, salt, KEY_LENGTH);

    function hashPassword(password) {
        const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
        return `${salt}:${deriveKey(password, salt).toString('hex')}`;
    }

    function verifyPassword(password, stored) {
        if (!password || !stored) return false;
        const [salt, hash] = stored.split(':');
        const derived = deriveKey(password, salt);
        const expected = Buffer.from(hash, 'hex');
        return expected.length === derived.length && crypto.timingSafeEqual(expected, derived);
    }

    function sign(payload) {
        return crypto.createHmac('sha256', config.secretKey).update(payload).digest('base64url');
    }

    function issueToken(userId) {
        const body = Buffer.from(JSON.stringify({ sub: userId, exp: Date.now() + config.tokenTtlMs })).toString('base64url');
        return `${body}.${sign(body)}`;
    }

    function readToken(token = '') {
        const [body, signature] = token.split('.');
        if (!body || !signature) return null;

        const expected = Buffer.from(sign(body));
        const received = Buffer.from(signature);
        if (expected.length !== received.length || !crypto.timingSafeEqual(expected, received)) return null;

        try {
            const { sub, exp } = JSON.parse(Buffer.from(body, 'base64url').toString());
            return exp > Date.now() ? sub : null;
        } catch {
            return null;
        }
    }

    return { hashPassword, verifyPassword, issueToken, readToken };
};
