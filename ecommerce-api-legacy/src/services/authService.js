const crypto = require('crypto');

module.exports = function createAuthService(config) {
    function hashPassword(password) {
        const salt = crypto.randomBytes(16).toString('hex');
        const derived = crypto.scryptSync(password, salt, 64).toString('hex');
        return `${salt}:${derived}`;
    }

    function verifyPassword(password, stored) {
        if (!password || !stored) return false;
        const [salt, hash] = stored.split(':');
        const derived = crypto.scryptSync(password, salt, 64);
        const expected = Buffer.from(hash, 'hex');
        return expected.length === derived.length && crypto.timingSafeEqual(expected, derived);
    }

    function isValidPasswordInput(password) {
        return typeof password === 'string' && password.length > 0;
    }

    function isWellTypedPasswordInput(password) {
        return password === undefined || typeof password === 'string';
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

    return {
        hashPassword, verifyPassword, issueToken, readToken, isValidPasswordInput, isWellTypedPasswordInput,
    };
};
