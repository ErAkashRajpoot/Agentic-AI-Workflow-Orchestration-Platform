import React from 'react';
import styled from 'styled-components';

const Radio = () => {
  return (
    <StyledWrapper>
      <div className="article-feedback-container">
        <div className="article-feedback-wrapper">
          <input className="input" id="yes" defaultValue="yes" name="article" type="radio" />
          <label className="article-feedback" htmlFor="yes"> Seq </label>
          <input className="input" id="no" defaultValue="no" name="article" type="radio" />
          <label className="article-feedback" htmlFor="no"> Par </label>
        </div>
      </div>
    </StyledWrapper>
  );
}

const StyledWrapper = styled.div`
  .article-feedback-container {
    --primary-color: #000000;
    --secondary-color: #000000;
    --tab-text-color: #ffffff;
    --heading-color: #000000;
    --hover: #494b4f;
    display: flex;
    flex-direction: column;
    align-items: center;
    row-gap: 16px;
    font-family: "Montserrat", sans-serif;
    font-optical-sizing: auto;
  }
  .article-feedback-heading {
    font-size: 18px;
    font-weight: 600;
    color: var(--heading-color);
  }
  .article-feedback-wrapper {
    display: flex;
    align-items: center;
  }
  .article-feedback-wrapper .input {
    display: none;
  }
  .article-feedback {
    flex-grow: 1;
    text-align: center;
    padding: 8px 24px;
    font-size: 14px;
    background: var(--tab-text-color);
    border: 1px solid var(--primary-color);
    color: var(--secondary-color);
    font-weight: 500;
    cursor: pointer;
    transition: 0.2s ease-in-out;
  }
  .article-feedback-wrapper > .article-feedback:nth-child(2) {
    border-radius: 4px 0px 0px 4px;
  }
  .article-feedback-wrapper > .article-feedback:nth-child(4) {
    border-radius: 0px 4px 4px 0px;
  }
  .article-feedback:hover {
    background: var(--hover);
    color: var(--tab-text-color);
    border-color: var(--hover);
  }
  .article-feedback:active {
    transform: scale(0.9);
  }
  .input:checked + label.article-feedback {
    background: var(--primary-color);
    color: var(--tab-text-color);
  }`;

export default Radio;
